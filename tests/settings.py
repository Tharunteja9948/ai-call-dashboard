import os

os.environ.setdefault("DB_ENGINE", "sqlite")

from config.settings import *  # noqa: F401, F403, E402

if os.environ.get("TEST_USE_MYSQL") != "1":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    }
