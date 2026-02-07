import os
import reflex as rx

# Check if running locally (not in Cloud Run and not exporting)
IS_LOCAL = os.getenv("K_SERVICE") is None and os.getenv("REFLEX_ENV_MODE") != "prod"

# Production URLs
API_URL = "https://bilimano-reflex-backend-997427572154.us-central1.run.app"
DEPLOY_URL = "https://bilimano-485417.web.app"

config = rx.Config(
    app_name="bilimano",
    title="Bilimano - Local Services Marketplace",
    api_url=None if IS_LOCAL else API_URL,
    deploy_url=None if IS_LOCAL else DEPLOY_URL,
    cors_allowed_origins=[
        "*",
        "https://bilimano-485417.web.app",
        "https://bilimano-485417.firebaseapp.com",
        DEPLOY_URL,
    ],
)
