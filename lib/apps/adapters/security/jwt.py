
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from jwt.exceptions import InvalidTokenError

from lib.apps.config.settings import settings


def _signing_key() -> str:
    key = settings.JWT_SECRET_KEY

    if not isinstance(key, str) or len(key.strip()) < 32:
        raise RuntimeError(
            "JWT_SECRET_KEY must contain at least 32 characters."
        )

    return key


def _algorithm() -> str:
    if settings.JWT_ALGORITHM != "HS256":
        raise RuntimeError("Only HS256 is supported.")

    return "HS256"


def _create_token(
    admin_id: str,
    token_type: str,
    expires_delta: timedelta,
) -> tuple[str, datetime]:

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


def create_access_token(admin_id: str) -> str:
    token, _ = _create_token(
        admin_id=admin_id,
        token_type="access",
        expires_delta=timedelta(
            minutes=int(settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        ),
    )

    return token


def create_refresh_token(admin_id: str) -> tuple[str, datetime]:
    return _create_token(
        admin_id=admin_id,
        token_type="refresh",
        expires_delta=timedelta(
            days=int(settings.REFRESH_TOKEN_EXPIRE_DAYS)
        ),
    )


def decode_token(
    token: str,
    expected_type: str | None = None,
) -> dict[str, Any]:

    if not isinstance(token, str) or not token.strip():
        raise InvalidTokenError("Token is missing.")

    payload = jwt.decode(
        token,
        _signing_key(),
        algorithms=[_algorithm()],
        options={
            "require": ["sub", "type", "exp", "iat", "jti"],
        },
    )

    if not isinstance(payload.get("sub"), str) or not payload["sub"]:
        raise InvalidTokenError("Invalid token subject.")

    if payload.get("type") not in ("access", "refresh"):
        raise InvalidTokenError("Invalid token type.")

    if expected_type and payload["type"] != expected_type:
        raise InvalidTokenError(
            f"Expected a {expected_type} token."
        )

    return payload


def hash_refresh_token(token: str) -> str:
    if not isinstance(token, str) or not token:
        raise ValueError("Invalid refresh token.")

    return hmac.new(
        _signing_key().encode("utf-8"),
        token.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def verify_refresh_token_hash(
    token: str,
    stored_hash: str,
) -> bool:

    if not token or not stored_hash:
        return False

    calculated_hash = hash_refresh_token(token)

    return hmac.compare_digest(calculated_hash, stored_hash)
