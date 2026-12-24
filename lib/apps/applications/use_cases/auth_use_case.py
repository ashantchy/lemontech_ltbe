from datetime import datetime, timezone
import jwt
from jwt.exceptions import InvalidTokenError

from lib.apps.domain.entities.admin import Admin
from lib.apps.domain.repositories.auth_repository import AuthRepository

from lib.apps.adapters.security.password import hash_password, verify_password
from lib.apps.adapters.security.jwt import create_access_token, create_refresh_token, hash_refresh_token, decode_token


class CreateAdmin:
  
  def __init__(self, repository: AuthRepository):
    self._repository = repository
    
  async def execute(self, data):
    existing = await self._repository.get_by_email(str(data.email))
    
    if existing: 
      raise ValueError("Admin email already registered")
    
    admin = Admin(
      id = "",
      name = data.name,
      email=str(data.email).lower(),
      password_hash=hash_password(data.password),
      role="admin",
      is_active=True,
      created_at=datetime.now(timezone.utc)
    )
    
    return await self._repository.create_admin(admin)
  
  

class LoginAdmin:

    def __init__(self, repository: AuthRepository):
        self._repository = repository

    async def execute(self, email: str, password: str):

        admin = await self._repository.get_by_email(
            email.strip().lower()
        )

        if not admin or not verify_password(
            password,
            admin.password_hash,
        ):
            raise ValueError("Invalid email or password.")

        if not admin.is_active or admin.role != "admin":
            raise ValueError("Administrator account is inactive.")

        access_token = create_access_token(admin.id)

        refresh_token, expires_at = create_refresh_token(admin.id)

        await self._repository.save_refresh_session(
            admin_id=admin.id,
            token_hash=hash_refresh_token(refresh_token),
            expires_at=expires_at,
        )

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "admin": admin,
        }


class RefreshSession:

    def __init__(self, repository: AuthRepository):
        self._repository = repository

    async def execute(self, refresh_token: str):

        try:
            payload = decode_token(
                refresh_token,
                expected_type="refresh",
            )

        except InvalidTokenError:
            raise ValueError("Invalid or expired refresh token.")

        old_hash = hash_refresh_token(refresh_token)

        session = await self._repository.get_refresh_session(
            old_hash
        )

        if not session:
            raise ValueError("Refresh session expired or revoked.")

        admin_id = payload["sub"]

        admin = await self._repository.get_by_id(admin_id)

        if not admin or not admin.is_active or admin.role != "admin":
            await self._repository.delete_refresh_session(old_hash)
            raise ValueError("Administrator account is inactive.")

        # Revoke the old refresh token.
        await self._repository.delete_refresh_session(old_hash)

        # Generate new tokens.
        access_token = create_access_token(admin.id)

        new_refresh_token, expires_at = create_refresh_token(admin.id)

        # Store the new refresh token hash.
        await self._repository.save_refresh_session(
            admin_id=admin.id,
            token_hash=hash_refresh_token(new_refresh_token),
            expires_at=expires_at,
        )

        return {
            "access_token": access_token,
            "refresh_token": new_refresh_token,
            "admin": admin,
        }

    
class GetCurrentAdmin:
  
  def __init__(self, repository: AuthRepository):
    self._repository = repository
    
  async def execute(self, admin_id: str):
    admin = await self._repository.get_by_id(admin_id)
    
    if not admin or not admin.is_active:
      return None
    
    return admin
  
  