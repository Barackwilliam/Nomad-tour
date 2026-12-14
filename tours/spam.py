"""Stop bots filling the enquiry/booking forms, without a captcha for real visitors.

Layers (any one is enough to drop a submission):
  1. honeypot  - hidden "website" field that people never see
  2. form token - signed timestamp put in the form when the page is shown;
                  missing/forged token, or a form sent in under MIN_SECONDS, is a bot
  3. human flag - set by site.js when a person types or taps in the form
  4. content   - links in name/phone/country, link-stuffed messages, random-letter names
  5. rate limit - too many enquiries from one IP address
  6. duplicates - the same email and message sent again within a day

Bots get the normal "thank you" page, so they don't learn they were blocked,
but nothing is saved and no email is sent.
"""
import hashlib
import json
import urllib.parse
import urllib.request
import logging
import re
import time

from django.core import signing
from django.core.cache import cache

log = logging.getLogger("tours")

VERIFY_URL = "https://www.google.com/recaptcha/api/siteverify"
SALT = "tours.enquiry-form"
MIN_SECONDS = 3  # nobody fills in name + email faster than this
MAX_AGE = 3 * 24 * 3600  # older forms ask the visitor to send again
RATE_LIMITS = [(600, 3), (24 * 3600, 8)]  # (window in seconds, max enquiries per IP)

URL_RE = re.compile(r"(https?://|www\.|\[url|<a\s|\.(ru|xyz|top|click|link|shop)\b)", re.I)


# Form-probing bots send placeholder names like "Test User" or "asdf".
TEST_NAME_RE = re.compile(r"(test(ing)?|tester|test\s*user|user\s*test|asdf\w*|qwerty\w*|xxx+|aaa+|abc|sample|demo)", re.I)


class Expired(Exception):
    """The page was open for days; not spam, but the visitor must send again."""


def make_token():
    return signing.dumps(int(time.time()), salt=SALT)


def _client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    return (forwarded.split(",")[0].strip() if forwarded else "") or request.META.get("REMOTE_ADDR", "")


def _random_name(name):
    """Bot names look like 'kJHqzXwPfeLm': one long word with capitals in odd places and few vowels."""
    for word in name.split():
        letters = re.sub(r"[^A-Za-z]", "", word)
        if len(letters) < 8 or letters.isupper():
            continue
        inner_caps = sum(1 for ch in letters[1:] if ch.isupper())
        vowels = sum(1 for ch in letters.lower() if ch in "aeiouy")
        if inner_caps >= 3 or vowels / len(letters) < 0.2:
            return True
    return False


def check(request):
    """Return a reason string when the POST looks like a bot, else None. May raise Expired."""
    data = request.POST
    if data.get("website"):
        return "honeypot"

    try:
        sent_at = signing.loads(data.get("ft", ""), salt=SALT)
    except signing.BadSignature:
        return "no form token"
    age = time.time() - sent_at
    if age < MIN_SECONDS:
        return f"sent in {age:.1f}s"
    if data.get("hm") != "1":
        return "no human interaction"

    name = data.get("full_name", "")
    if any(URL_RE.search(data.get(f, "")) for f in ("full_name", "phone", "country")):
        return "link in name/phone/country"
    if len(re.findall(r"https?://|www\.", data.get("message", ""), re.I)) >= 2 or re.search(r"\[url|<a\s", data.get("message", ""), re.I):
        return "links in message"
    if _random_name(name):
        return "random name"
    if sum(ch.isalpha() for ch in data.get("phone", "")) > 3:
        return "letters in phone"
    if TEST_NAME_RE.fullmatch(name.strip()):
        return "test name"
    digits = re.sub(r"\D", "", data.get("phone", ""))
    if re.search(r"(\d)\1{5,}", digits) or digits in ("1234567890", "0123456789"):
        return "fake phone number"

    if age > MAX_AGE:
        raise Expired
    return None


def check_volume(request):
    """Rate limit per IP and drop repeats. Call only for forms that passed validation."""
    data = request.POST
    ip = _client_ip(request)
    keys = [(f"enq-rate:{window}:{ip}", window, limit) for window, limit in RATE_LIMITS]
    for key, window, limit in keys:
        if cache.get(key, 0) >= limit:
            return f"rate limit {limit}/{window}s"
    fingerprint = hashlib.sha1("|".join([request.path, data.get("departure_id", ""), data.get("travel_date", ""),
                                     data.get("email", "").lower(), data.get("message", "").strip()]).encode()).hexdigest()
    if not cache.add(f"enq-dup:{fingerprint}", 1, 24 * 3600):
        return "duplicate"
    for key, window, _ in keys:
        if not cache.add(key, 1, window):
            try:
                cache.incr(key)
            except ValueError:
                cache.set(key, 1, window)
    return None


def captcha_ok(request):
    """Check Google reCAPTCHA. True when it passed (or reCAPTCHA is not set up)."""
    from django.conf import settings

    if not settings.RECAPTCHA_SECRET_KEY:
        return True
    token = request.POST.get("g-recaptcha-response", "")
    if not token:
        return False
    body = urllib.parse.urlencode(
        {"secret": settings.RECAPTCHA_SECRET_KEY, "response": token, "remoteip": _client_ip(request)}
    ).encode()
    try:
        with urllib.request.urlopen(VERIFY_URL, data=body, timeout=8) as res:
            return bool(json.loads(res.read()).get("success"))
    except Exception:  # Google unreachable: don't lose a real booking, the other checks still apply
        log.exception("reCAPTCHA check failed, letting the enquiry through")
        return True


def log_blocked(request, reason):
    log.warning("Blocked bot enquiry (%s) from %s: %s", reason, _client_ip(request), request.POST.get("email", "")[:80])
