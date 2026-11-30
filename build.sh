#!/usr/bin/env bash
# Render build step (Build Command = ./build.sh)
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py ensure_admin
# Loads the starting tours, departures and photos the first time only.
python manage.py seed_site --if-empty
# Swaps in the client's newer photos where the original seed photo is still used.
python manage.py update_photos
# New packages and SEO titles requested after launch (keeps dashboard edits).
python manage.py apply_updates
