
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from jwt.exceptions import InvalidTokenError

from lib.apps.config.settings import settings


# =========================================================
# JWT CONFIGURATION
# =========================================================

def _signing_key() -> str:
    """
    Return the JWT signing key after validating configuration.
    """

    key = settings.JWT_SECRET_KEY

    if not isinstance(key, str) or not key.strip():
        raise RuntimeError(
            "JWT_SECRET_KEY is missing or not configured."
        )

    if len(key) < 32:
        raise RuntimeError(
            "JWT_SECRET_KEY must contain at least 32 characters."
        )

    return key


def _algorithm() -> str:
    """
    Return the configured JWT algorithm.
    """

    algorithm = settings.JWT_ALGORITHM

    if algorithm != "HS256":
        raise RuntimeError(
            "Unsupported JWT algorithm. Only HS256 is allowed."
        )

    return algorithm


# =========================================================
# TOKEN GENERATION
# =========================================================

def _create_token(
    admin_id: str,
    token_type: str,
    expires_delta: timedelta,
) -> tuple[str, datetime]:
    """
    Generate an access or refresh JWT token.
    """

    if not admin_id:
        raise ValueError("Admin ID cannot be empty.")

    now = datetime.now(timezone.utc)
    expires_at = now + expires_delta

    payload = {
        "sub": str(admin_id),
        "type": token_type,
        "jti": secrets.token_urlsafe(32),
        "iat": now,
        "exp": expires_at,
    }

    token = jwt.encode(
        payload,
        _signing_key(),
        algorithm=_algorithm(),
    )

    return token, expires_at


# =========================================================
# ACCESS TOKEN
# =========================================================

def create_access_token(admin_id: str) -> str:
    """
    Create a short-lived access token.
    """

    token, _ = _create_token(
        admin_id=admin_id,
        token_type="access",
        expires_delta=timedelta(
            minutes=int(
                settings.ACCESS_TOKEN_EXPIRE_MINUTES
            )
        ),
    )

    return token


# =========================================================
# REFRESH TOKEN
# =========================================================

def create_refresh_token(
    admin_id: str,
) -> tuple[str, datetime]:
    """
    Create a long-lived refresh token.
    """

    return _create_token(
        admin_id=admin_id,
        token_type="refresh",
        expires_delta=timedelta(
            days=int(
                settings.REFRESH_TOKEN_EXPIRE_DAYS
            )
        ),
    )


# =========================================================
# TOKEN DECODING
# =========================================================

def decode_token(
    token: str,
    expected_type: str | None = None,
) -> dict[str, Any]:
    """
    Decode and validate a JWT token.

    Raises InvalidTokenError for invalid tokens.
    """

    if not token or not isinstance(token, str):
        raise InvalidTokenError("Invalid token.")

    payload = jwt.decode(
        token,
        _signing_key(),
        algorithms=[_algorithm()],
        options={
            "require": [
                "sub",
                "type",
                "exp",
                "iat",
                "jti",
            ],
        },
    )

    if expected_type is not None:
        if payload.get("type") != expected_type:
            raise InvalidTokenError(
                f"Expected {expected_type} token."
            )

    return payload


# =========================================================
# REFRESH TOKEN HASHING
# =========================================================

def hash_refresh_token(token: str) -> str:
    """
    Hash refresh token before database storage.

    Never store the original refresh token in the database.
    """

    if not token or not isinstance(token, str):
        raise ValueError("Invalid refresh token.")

    return hmac.new(
        _signing_key().encode("utf-8"),
        token.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


# =========================================================
# REFRESH TOKEN HASH VERIFICATION
# =========================================================

def verify_refresh_token_hash(
    token: str,
    stored_hash: str,
) -> bool:
    """
    Verify a refresh token against its stored hash.
    """

    if not token or not stored_hash:
        return False

    calculated_hash = hash_refresh_token(token)

    return hmac.compare_digest(
        calculated_hash,
        stored_hash,
    )
