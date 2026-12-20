import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from lib.apps.config.settings import settings


def _signing_key() -> str:
    key = settings.JWT_SECRET_KEY
    if not isinstance(key, str) or not key.strip():
        raise RuntimeError("JWT_SECRET_KEY is not configured")
    return key


def create_access_token(admin_id: str) -> str:
    key = _signing_key()
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=int(settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload = {
        "sub": admin_id,
        "type": "access",
        "jti": secrets.token_urlsafe(16),
        "exp": expires_at,
    }
    return jwt.encode(payload, key, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(admin_id: str):
    key = _signing_key()
    expires_at = datetime.now(timezone.utc) + timedelta(
        days=int(settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    payload = {
        "sub": admin_id,
        "type": "refresh",
        "jti": secrets.token_urlsafe(32),
        "exp": expires_at,
    }
    token = jwt.encode(payload, key, algorithm=settings.JWT_ALGORITHM)
    return token, expires_at


def decode_token(token: str, expected_type: str | None = None) -> dict:
    key = _signing_key()
    payload = jwt.decode(token, key, algorithms=[settings.JWT_ALGORITHM])
    if expected_type is not None and payload.get("type") != expected_type:
        raise jwt.InvalidTokenError(f"Expected {expected_type} token")
    return payload


def hash_refresh_token(token: str) -> str:
    key = _signing_key().encode()
    return hmac.new(key, token.encode(), hashlib.sha256).hexdigest()