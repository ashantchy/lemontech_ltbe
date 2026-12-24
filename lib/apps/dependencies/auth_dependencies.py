
import logging

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt.exceptions import InvalidTokenError

from lib.apps.adapters.database.mongodb import get_database
from lib.apps.adapters.repositories.auth_repository_impl import AuthRepositoryImpl
from lib.apps.adapters.security.jwt import decode_token

from lib.apps.applications.use_cases.auth_use_case import (
    CreateAdmin,
    LoginAdmin,
    RefreshSession,
    GetCurrentAdmin,
)

bearer_scheme = HTTPBearer(auto_error=False)
logger = logging.getLogger(__name__)


def get_auth_repository(database=Depends(get_database)):
    return AuthRepositoryImpl(database)


def get_create_admin_use_case(
    repository=Depends(get_auth_repository),
):
    return CreateAdmin(repository)


def get_login_admin_use_case(
    repository=Depends(get_auth_repository),
):
    return LoginAdmin(repository)


def get_refresh_session_use_case(
    repository=Depends(get_auth_repository),
):
    return RefreshSession(repository)


def get_current_admin_use_case(
    repository=Depends(get_auth_repository),
):
    return GetCurrentAdmin(repository)


async def require_admin(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    use_case: GetCurrentAdmin = Depends(get_current_admin_use_case),
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = decode_token(
            credentials.credentials,
            expected_type="access",
        )

        admin_id = payload["sub"]

    except InvalidTokenError as error:
        logger.warning(
            "Rejected access token: %s",
            type(error).__name__,
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error

    admin = await use_case.execute(admin_id)

    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Administrator not found or inactive.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if admin.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required.",
        )

    return admin
