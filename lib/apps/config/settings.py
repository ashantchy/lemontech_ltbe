
import os

from dotenv import find_dotenv, load_dotenv


# Load local environment variables.
# Vercel uses its configured environment variables.
load_dotenv(find_dotenv(), override=False)


class Settings:
    # =====================================================
    # APPLICATION
    # =====================================================

    APP_NAME: str = os.getenv(
        "APP_NAME",
        "Contact API",
    )

    API_PREFIX: str = os.getenv(
        "API_PREFIX",
        "/api",
    )

    # =====================================================
    # DATABASE
    # =====================================================

    MONGO_URI: str = os.getenv(
        "MONGODB_URI",
        os.getenv("MONGO_URI", "mongodb://localhost:27017"),
    )

    DATABASE_NAME: str = os.getenv(
        "DATABASE_NAME",
        "contact_db",
    )

    # =====================================================
    # APPLICATION SECURITY
    # =====================================================

    API_SECRET_KEY: str = os.getenv(
        "API_SECRET_KEY",
        "",
    )

    # =====================================================
    # JWT AUTHENTICATION
    # =====================================================

    JWT_SECRET_KEY: str = os.getenv(
        "JWT_SECRET_KEY",
        "",
    )

    JWT_ALGORITHM: str = os.getenv(
        "JWT_ALGORITHM",
        "HS256",
    )

    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15")
    )

    REFRESH_TOKEN_EXPIRE_DAYS: int = int(
        os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")
    )

    # =====================================================
    # COOKIE CONFIGURATION
    # =====================================================

    COOKIE_SECURE: bool = (
        os.getenv("COOKIE_SECURE", "true").lower() == "true"
    )

    COOKIE_HTTPONLY: bool = True

    COOKIE_SAMESITE: str = os.getenv(
        "COOKIE_SAMESITE",
        "lax",
    )

    # =====================================================
    # CORS CONFIGURATION
    # =====================================================

    @property
    def cors_origin(self) -> list[str]:
        raw_origins = os.getenv(
            "CORS_ORIGINS",
            (
                "http://localhost:3000,"
                "http://127.0.0.1:3000,"
                "https://lemontechnepal.com,"
                "https://lemontechltbe.vercel.app"
            ),
        )

        return [
            origin.strip()
            for origin in raw_origins.split(",")
            if origin.strip()
        ]


settings = Settings()
