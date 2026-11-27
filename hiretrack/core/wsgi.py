"""WSGI config for HireTrack."""
import os
from pathlib import Path
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hiretrack.core.settings")

application = get_wsgi_application()

# Initialize ephemeral SQLite DB in /tmp on cold start when running on Vercel
if os.environ.get("VERCEL") and not os.environ.get("DB_ENGINE"):
    db_path = Path("/tmp/db.sqlite3")
    if not db_path.exists():
        from django.core.management import call_command
        call_command("migrate", "--noinput", verbosity=0)

app = application
