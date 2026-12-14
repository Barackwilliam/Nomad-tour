# CLAUDE.md — Nomad Explorer Tours

Faili hili ni "kumbukumbu" ya project. Linasomwa kiotomatiki mwanzoni mwa kila session. Ni chanzo kikuu cha ukweli kuhusu project hii: lisome kwanza, liamini, na liweke likiwa sahihi.

## 🔒 SHERIA ZA KUDUMU (Claude: soma na fuata hizi kila session)

### A. Mwanzo wa session
- Soma faili hili lote kabla ya kufanya kitu chochote.
- Kama sehemu zilizo chini bado zina [placeholders]: chunguza code, jaza kila sehemu, commit na push, kisha nieleze kwa ufupi ulichojaza.
- Kama faili tayari limejazwa: nieleze kwa mistari 3-5 hali ilivyo sasa na hatua inayofuata, kisha niulize tuanze na nini. Usianze kazi kabla sijajibu.
- Usisome files nyingi bila sababu. Soma tu zinazohitajika kwa kazi iliyopo, ili kuokoa token.

### B. Wakati wa kazi
- Fuata Maamuzi muhimu na Conventions zilizo hapa chini. Usizijadili upya bila sababu.
- Ukitaka kufanya kitu kinachopingana na faili hili, niulize kwanza.
- Kabla ya mabadiliko makubwa (kufuta files, kubadilisha database schema, kubadilisha stack, ku-install dependencies mpya), nieleze mpango kwa ufupi na usubiri nikubali.
- Kazi ikiwa na hatua nyingi, fanya hatua moja baada ya nyingine na uthibitishe kila moja inafanya kazi.
- Majibu yawe mafupi na ya moja kwa moja. Usirudie code nzima kama umebadilisha mistari michache tu.

### C. Ku-update faili hili (kiotomatiki)
- Kila unapokamilisha kazi kamili (feature, bug fix, refactor, au badiliko la muundo), update faili hili KABLA ya ku-commit, na mabadiliko yake yaingie kwenye commit ile ile.
- Sehemu za ku-update: Hali ilivyo sasa, Hatua zinazofuata, Maamuzi muhimu (pamoja na sababu), Bugs zinazojulikana, na Stack / Muundo / Commands / Env vars ikiwa zimebadilika.
- Usi-update kwa kila badiliko dogo (typo, mstari mmoja). Ni kwa kila kazi iliyokamilika tu.
- Nikisema "tumemaliza", fanya update ya mwisho, commit, push, kisha nionyeshe kwa ufupi ulichobadilisha.

### D. Ubora wa faili hili
- Andika hali ya sasa tu, sio historia ("leo tulifanya…" hapana).
- Lisizidi mistari ~200. Likikaribia, fupisha na ondoa maelezo yaliyopitwa na wakati.
- Usiguse sehemu ambazo hazijabadilika.
- KAMWE usiweke password, API keys, tokens, au data binafsi humu.

### E. Git
- Commit messages ziwe wazi, kwa mfano: `feat: ongeza login ya Google`, `fix: rekebisha hesabu ya bei`.
- Angalia Git workflow kwenye sehemu ya Conventions.
- Usi-commit `.env`, `db.sqlite3`, `media/` au files zenye siri.

## 📌 Project ni nini
Website ya kampuni ya utalii **Nomad Explorer Tours** (Moshi & Arusha, Tanzania), inayojengwa kwa ajili ya mteja wa Barack. Inaonyesha safari, Kilimanjaro, trekking, Zanzibar, day trips na group departures hadi Desemba 2027. Lengo kuu ni kupata enquiries/bookings, na mteja anasimamia kila kitu mwenyewe kupitia dashboard (`/admin/`). Inatakiwa iwe nzuri sana na fast sana.

## 🛠️ Tech stack
- Lugha: Python 3.13, HTML/CSS/JS ya kawaida (hakuna framework ya frontend wala build step)
- Frontend: Django templates, `tours/static/tours/css/site.css`, `site.js`, fonts za ndani (Inter + DM Serif Display)
- Backend: Django 5.2, admin kwa django-unfold
- Database: PostgreSQL (Supabase, Session pooler); SQLite locally bila `DATABASE_URL`
- Picha: Supabase Storage (bucket `nomad`, Public) kupitia django-storages S3; zinageuzwa WebP + nakala 480/800/1200px
- Hosting / Deploy: Render (web service, branch `main`, `bash build.sh`, gunicorn); domain kwenye DNS ya cPanel (A record → Render)
- Huduma za nje: email ya cPanel (SMTP) au Brevo API; WhatsApp links (wa.me); Pesapal payment link; Tawk.to live chat (ID kwenye Site settings)

## 📁 Muundo wa project
```
config/                      # settings.py (env vars zote), urls.py
tours/models.py              # Tour, TourDay, TourPrice, TourImage, Category, GroupDeparture, Enquiry, Page, FAQ, Testimonial, SiteSettings
tours/views.py               # kurasa zote, fomu za enquiry, email (_notify)
tours/admin.py, dashboard.py # dashboard ya mteja (Unfold)
tours/spam.py                # ulinzi wa fomu dhidi ya bots (honeypot, token ya muda, rate limit)
tours/mailer.py              # kutuma email: Brevo API au SMTP, kwa background thread
tours/images.py              # WebP + nakala ndogo za picha (srcset)
tours/cache.py, signals.py   # cache ya data; inajisafisha kila save kwenye dashboard
tours/seo.py, sitemaps.py    # JSON-LD, sitemap, robots
tours/seasons.py             # "When to go" mwezi kwa mwezi
tours/templates/tours/       # HTML (base, home, tour_detail, departures, ...), email/ (templates za email)
tours/seed/                  # data.json + images/ (data ya mwanzo), updates/ (packages mpya baada ya launch)
tours/management/commands/   # seed_site, update_photos, apply_updates, make_image_variants, ensure_admin, send_test_email
templates/admin/index.html   # ukurasa wa kwanza wa dashboard
build.sh, render.yaml        # deploy ya Render
```

## ▶️ Jinsi ya ku-run
```
pip install -r requirements.txt
DEBUG=1 python manage.py migrate && DEBUG=1 python manage.py seed_site
DEBUG=1 python manage.py runserver
bash build.sh                       # build ya Render (collectstatic, migrate, admin, seed, updates)
DEBUG=1 python manage.py test tours # tests (zote lazima zipite kabla ya push)
```

## 🔑 Environment variables
- `SECRET_KEY`, `DEBUG`: Django
- `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `SITE_URL`: domain ya site (SITE_URL inatumika kwenye SEO na picha za email)
- `DATABASE_URL`, `DB_SSL_REQUIRE`, `DB_CONN_MAX_AGE`: Supabase Postgres
- `SUPABASE_URL`, `SUPABASE_BUCKET`, `SUPABASE_S3_ACCESS_KEY_ID`, `SUPABASE_S3_SECRET_ACCESS_KEY`, `SUPABASE_S3_REGION`: picha
- `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_PASSWORD`: admin wa kwanza (ensure_admin)
- `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_SSL`, `EMAIL_USE_TLS`: SMTP ya cPanel
- `BREVO_API_KEY`: badala ya SMTP (Render free plan inazuia SMTP)
- `RECAPTCHA_SITE_KEY`, `RECAPTCHA_SECRET_KEY`: Google reCAPTCHA v2 kwenye fomu za enquiry (tupu = imezimwa)
- `DEFAULT_FROM_EMAIL`, `EMAIL_FROM_NAME`, `ENQUIRY_NOTIFY_EMAIL`, `SEND_CUSTOMER_CONFIRMATION`, `EMAIL_ASYNC`: email za enquiry
- `CACHE_DIR`, `LOG_LEVEL`, `SECURE_SSL_REDIRECT`, `SECURE_HSTS_SECONDS`: hiari

## 🧭 Maamuzi muhimu
- Django templates + CSS/JS ya kawaida bila framework, kwa sababu ya kasi (Lighthouse 98–100) na urahisi wa kudumisha.
- Maudhui yote yanabadilishwa kwenye dashboard; maandishi yasiwekwe kwenye templates kama mteja anaweza kuyahitaji kubadilisha.
- Mabadiliko ya data baada ya launch yanafanywa na commands (`update_photos`, `apply_updates`) zinazoendeshwa kila deploy na zinabadilisha tu kilicho bado cha asili, ili zisifute kazi ya mteja kwenye dashboard.
- Picha zote ni WebP + srcset; picha za dropdown/slides zinapakiwa baadaye, kwa sababu ya kasi.
- Muundo wa desktop ni ule wa mwanzo (hero ya picha nzima, menu ya juu); kwenye simu menu ni sidebar ya kushoto, rangi `#15170f`. Mteja alikataa menu inayoelea na muundo wa "new identity".
- Group departures zinaonyeshwa kuanzia leo hadi 31 Des ya `departures_year` (2027); kila tarehe inafungua itinerary ya package yake; deposit ya group departures ni 10% (mteja anaweza kubadilisha kwa kila tarehe).
- Email: SMTP ya cPanel kama `EMAIL_HOST` ipo, Brevo kama `BREVO_API_KEY` ipo; zinatumwa kwa background na kushindwa kwake hakupotezi enquiry.
- Tawk.to inapakiwa sekunde 3.5 baada ya ukurasa kumaliza na iko chini kushoto, ili isipunguze kasi wala kufunika kitufe cha WhatsApp.
- Bots kwenye fomu za booking: tabaka kadhaa bila captcha (honeypot, token iliyosainiwa + sekunde 3, alama ya JS kwamba mtu ameandika, maudhui yenye links/majina ya kubuni au "Test User"/namba za uongo kama +79990000000, max 3 kwa IP kila dakika 10 / 8 kwa siku, marudio). Bot inaonyeshwa "thank you" lakini haihifadhiwi wala email haitumwi. Juu ya hayo, Google reCAPTCHA v2 ("I'm not a robot"): script inapakiwa tu mtu akianza kujaza fomu, ili kurasa zibaki fast; Google ikishindwa kujibu, enquiry inapita (isipotee).
- Hakuna reviews/rating za kubuni: Testimonials ni tupu hadi mteja aweke za kweli.
- Anwani za site ya zamani (`*.php`) zina 301 redirect kwenda kurasa mpya, kwa ajili ya SEO.
- Slug ya package ikibadilishwa, anwani ya zamani inawekwa kwenye `SLUG_RENAMES` (`tours/models.py`) ili ipate 301 redirect; `apply_updates` ndiyo inabadilisha slug.

## 📐 Conventions
- Naming: Python snake_case, CSS BEM (`block__element--modifier`), slugs zenye maneno ya SEO.
- Mtindo wa code: CSS mobile-first; picha kupitia `{% picture %}`; mabadiliko ya data yawe idempotent; kila kipengele kipya kipate test kwenye `tours/tests.py`.
- Lugha ya UI: Kiingereza (wageni wa kimataifa). Maelezo kwa Barack, README na `.env.example`: Kiswahili.
- Git workflow: commit kwenye `claude/new-session-7mgn15` kisha push kwenye `main` na branch hiyo (Render inadeploy `main`). Repo: `Barackwilliam/Nomad-tour`.
- Epuka: kunakili maandishi ya site nyingine neno kwa neno, picha zenye ukungu (<900px) kwenye hero, CDNs za nje (fonts/JS), kubadilisha nameservers za domain (email ziko cPanel).

## ✅ Hali ilivyo sasa
Imekamilika:
- Site nzima: home, kategoria 6, packages 50, tour detail, group departures (56, Des 2026–Des 2027), plan trip, contact, about, FAQ, kurasa za taarifa, 404.
- Dashboard ya mteja: tours (itinerary, bei, gallery, "More information"), departures, enquiries, site settings, pages, FAQs.
- SEO: meta, Open Graph, JSON-LD, sitemap, robots, redirects za `.php`.
- Picha za mteja kwenye hero na safari packages; package ya siku 12 (Safari & Community Volunteering).
- Fomu za booking zinalindwa dhidi ya bots (`tours/spam.py`); zilizozuiwa zinaandikwa kwenye logs za Render ("Blocked bot enquiry").
- Email za enquiry zenye HTML templates (kwa mteja na uthibitisho kwa mgeni) kupitia cPanel SMTP.
- Iko hewani kwenye Render, domain imeunganishwa kupitia cPanel DNS.
- Tawk.to live chat: inaonekana pale mteja anapoweka code yake kwenye Site settings → SEO & analytics.

Inaendelea:
- Kusubiri majibu ya mteja kwa maswali yaliyo chini.

## 🐛 Bugs zinazojulikana
- Picha mbili kutoka WhatsApp (simba jike, chui) ni 1000px, zinaonekana laini kidogo kwenye skrini kubwa.

## 🎯 Hatua zinazofuata (kwa kipaumbele)
1. Kuweka keys za reCAPTCHA kwenye Render Environment (`RECAPTCHA_SITE_KEY`, `RECAPTCHA_SECRET_KEY`).
2. Mteja aweke code ya Tawk.to (Site settings → SEO & analytics → Tawk.to live chat).
3. Mteja athibitishe: bei ya Solo na included/excluded (park fees?) ya package ya siku 12, na kama siku 9–11 ni camping.
4. Mteja athibitishe tarehe 53 za group departures nilizopanga (3 tu ndizo zilitoka site ya zamani) na bei za "Price on request".
5. Kuweka reviews halisi za TripAdvisor na rating; picha za Kilimanjaro, Zanzibar na timu kama zipo.
6. Google Search Console + Analytics (`google_site_verification`, `google_analytics_id` kwenye Site settings).
7. Kushauri Render Starter plan ili site isilale.

Ilisasishwa mwisho: 2026-12-14
