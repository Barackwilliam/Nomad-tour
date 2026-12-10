"""Content updates requested by the client after launch. Runs on every deploy (build.sh).

Every change is applied only while the record still has its original value, so anything
the client later edits in the dashboard is never overwritten. Safe to run many times.
"""
import json
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction

from tours import cache as content_cache
from tours.models import SLUG_RENAMES, Category, Tour, TourDay, TourImage, TourPrice

SEED = Path(__file__).resolve().parents[2] / "seed"

# slug: {field: (old value, new value)}  -- title is the page's H1 heading
SEO = {
    "4-days-tanzania-camping-safari-from-moshi": {
        "meta_title": (
            ("", "4 Days Tanzania Budget Camping Safari from Moshi & Arusha"),
            "4-Day Tanzania Camping Safari from Moshi",  # the site adds " | Nomad Explorer Tours"
        ),
        "title": (
            (
                "4 Days Budget Camping Safari – Serengeti, Ngorongoro & Tarangire",
                "4 Days Tanzania Camping Safari – Tarangire, Serengeti & Ngorongoro",
            ),
            "4 Days Tanzania Budget Camping Safari – Tarangire, Serengeti & Ngorongoro",
        ),
        "overview": (
            "This is a short 4 Days Tanzania camping tour perfect for the budget traveller, in 4 Days Tanzania Budget "
            "Camping safari, you visit Tarangire National Park or Lake Manyara National Park, Serengeti National Park "
            "and the Ngorongoro Crater.",
            "Discover Tanzania with **Nomad Explorer Tours**, a locally owned, Maasai-led tour operator based in Moshi "
            "and Arusha. Our 4-day Tanzania budget camping safari takes you through Tarangire National Park, the famous "
            "Serengeti National Park and the spectacular Ngorongoro Crater.\n\n"
            "Enjoy incredible wildlife experiences, professional local safari guides, comfortable camping arrangements "
            "and personalized service at an affordable price.\n\n"
            "Book your Tanzania camping adventure directly with Nomad Explorer Tours and experience Tanzania with "
            "people who call it home.",
        ),
        "meta_description": (
            "",
            "Book a 4 Days Tanzania Budget Camping Safari from Moshi or Arusha. Explore Tarangire, Serengeti and "
            "Ngorongoro Crater with experienced local guides. Enjoy an affordable African safari with Nomad Explorer Tours.",
        ),
    },
    "3-days-serengeti-and-ngorongoro-lodge-safari": {
        "meta_title": ("", "3 Days Tanzania Lodge Safari from Moshi & Arusha"),
        "title": ("3 Days Serengeti & Ngorongoro Lodge Safari", "3 Days Serengeti & Ngorongoro Lodge Safari in Tanzania"),
    },
    # The Tarangire/Serengeti/Ngorongoro heading belongs to the 4-day safari: undo it on the 3-day one.
    "3-days-tanzania-camping-safari": {
        "meta_title": ("", "3 Days Tanzania Budget Camping Safari from Moshi & Arusha"),
        "title": ("3 Days Tanzania Camping Safari – Tarangire, Serengeti & Ngorongoro", "3 Days Tanzania Camping Safari"),
        "meta_description": (
            "Book a 3 Days Tanzania Budget Camping Safari from Moshi or Arusha. Explore Tarangire, Serengeti and "
            "Ngorongoro Crater with experienced local guides. Enjoy an affordable African safari with Nomad Explorer Tours.",
            "",
        ),
    },
}

NEW_TOURS = ["12-days-volunteering.json"]


class Command(BaseCommand):
    help = "Apply the client's post-launch content updates (new packages, SEO titles)."

    def handle(self, *args, **opts):
        changed = 0
        with transaction.atomic():
            for old_slug, new_slug in SLUG_RENAMES.items():
                if not Tour.objects.filter(slug=new_slug).exists():
                    changed += Tour.objects.filter(slug=old_slug).update(slug=new_slug)
            for slug, fields in SEO.items():
                tour = Tour.objects.filter(slug=slug).first()
                if not tour:
                    continue
                dirty = False
                for field, (old, new) in fields.items():
                    if getattr(tour, field) in (old if isinstance(old, tuple) else (old,)):
                        setattr(tour, field, new)
                        dirty = True
                if dirty:
                    tour.save()
                    changed += 1
            for name in NEW_TOURS:
                changed += self.create_tour(json.loads((SEED / "updates" / name).read_text()))
        content_cache.bump()
        self.stdout.write(self.style.SUCCESS(f"{changed} content updates applied."))

    def create_tour(self, t):
        if Tour.objects.filter(slug=t["slug"]).exists():
            return 0
        category = Category.objects.filter(slug=t["category"]).first()
        if category is None:
            return 0
        fields = {k: v for k, v in t.items() if k not in ("category", "prices", "days", "image", "gallery")}
        tour = Tour(category=category, **fields)
        with (SEED / "images" / t["image"]).open("rb") as fh:
            tour.image.save(t["image"], File(fh), save=False)
        tour.save()
        TourDay.objects.bulk_create([TourDay(tour=tour, **d) for d in t["days"]])
        TourPrice.objects.bulk_create([TourPrice(tour=tour, order=i, **p) for i, p in enumerate(t["prices"])])
        for i, name in enumerate(t["gallery"]):
            img = TourImage(tour=tour, order=i)
            with (SEED / "images" / name).open("rb") as fh:
                img.image.save(name, File(fh), save=False)
            img.save()
        return 1
