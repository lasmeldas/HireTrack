"""Vercel Serverless WSGI Entrypoint for HireTrack."""

import os
import sys
from pathlib import Path

# Ensure project root is on sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hiretrack.core.settings")

import django
from django.core.management import call_command
from django.core.wsgi import get_wsgi_application

django.setup()

# Initialize ephemeral SQLite DB in /tmp on cold start when running on Vercel
if os.environ.get("VERCEL") and not os.environ.get("DB_ENGINE"):
    db_path = Path("/tmp/db.sqlite3")
    if not db_path.exists():
        call_command("migrate", "--noinput", verbosity=0)

app = get_wsgi_application()
