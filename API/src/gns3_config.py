"""Configuration commune des scripts GNS3."""

import os
from pathlib import Path

from dotenv import load_dotenv

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_FILE)


def require_setting(name):
    value = os.getenv(name, "").strip()
    if not value:
        raise SystemExit(f"Configuration manquante : renseignez {name} dans {ENV_FILE}.")
    return value


def api_url():
    return require_setting("GNS3_API").rstrip("/")


def project_name():
    return require_setting("GNS3_PROJECT_NAME")
