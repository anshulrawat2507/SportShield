import os

from .config import env_bool
from .storage_service import cloud_storage_status


def get_cloud_status() -> dict:
    return {
        "app_env": os.getenv("APP_ENV", "local"),
        "deployment_target": "Google Cloud Run ready",
        "google_cloud_project": os.getenv("GOOGLE_CLOUD_PROJECT", ""),
        "google_cloud_region": os.getenv("GOOGLE_CLOUD_REGION", "us-central1"),
        "storage": cloud_storage_status(),
        "database": {
            "mode": "Firestore" if env_bool("USE_FIRESTORE") else "SQLite",
            "configured": env_bool("USE_FIRESTORE"),
        },
        "cloud_ready": True,
        "privacy_note": "Media is processed through a hybrid AI pipeline. Computer vision similarity runs server-side. Gemini is used for explanation and evidence generation. No secrets are exposed to the browser.",
    }
