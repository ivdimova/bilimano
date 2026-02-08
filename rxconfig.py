import os
import reflex as rx

# Check if running in production (Cloud Run or export mode)
IS_PROD = os.getenv("K_SERVICE") is not None or os.getenv("REFLEX_ENV_MODE") == "prod"

# Production URLs (can be overridden by environment variables)
API_URL = os.getenv("API_URL", "https://bilimano-reflex-backend-997427572154.us-central1.run.app")
DEPLOY_URL = os.getenv("DEPLOY_URL", "https://bilimano-485417.web.app")

if IS_PROD:
    config = rx.Config(
        app_name="bilimano",
        title="Bilimano - Local Services Marketplace",
        api_url=API_URL,
        deploy_url=DEPLOY_URL,
        cors_allowed_origins=[
            "https://bilimano-485417.web.app",
            "https://bilimano-485417.firebaseapp.com",
        ],
    )
else:
    config = rx.Config(
        app_name="bilimano",
        title="Bilimano - Local Services Marketplace",
    )
