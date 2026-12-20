from datetime import datetime, timezone
from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from lib.apps.domain.entities.admin import Admin
from lib.apps.domain.repositories.auth_repository import AuthRepository


class AuthRepositoryImpl(AuthRepository):
  def __init__(self, database):
    self.admins = database["admins"]
    self.session = database["admin_refresh_sessions"]

  @staticmethod
  def _to_entity(document) -> Admin | None:
    if not document:
      return None

    return Admin(
      id=str(document["_id"]),
      name=document["name"],
      email=document["email"],
      password_hash=document["password_hash"],
      role=document["role"],
      is_active=document["is_active"],
      created_at=document["created_at"],
    )

  async def get_by_email(self, email: str) -> Admin | None:
    document = await self.admins.find_one({"email": email.lower()})
    return self._to_entity(document)

  async def get_by_id(self, admin_id: str) -> Admin | None:
    if not ObjectId.is_valid(admin_id):
      return None
    document = await self.admins.find_one({"_id": ObjectId(admin_id)})
    return self._to_entity(document)

  async def create_admin(self, admin: Admin) -> Admin:
    document = {
      "name": admin.name,
      "email": admin.email.lower(),
      "password_hash": admin.password_hash,
      "role": "admin",
      "is_active": True,
      "created_at": datetime.now(timezone.utc),
    }

    try:
      result = await self.admins.insert_one(document)
    except DuplicateKeyError:
      raise ValueError("An administrator with this email already exists")

    document["_id"] = result.inserted_id

    entity = self._to_entity(document)
    if entity is None:
      raise RuntimeError("Failed to construct Admin entity from inserted document")

    return entity

  async def save_refresh_session(
    self, admin_id: str, token_hash: str, expires_at
  ):
    await self.session.insert_one({
      "admin_id": admin_id,
      "token_hash": token_hash,
      "expires_at": expires_at,
      "created_at": datetime.now(timezone.utc),
    })

  async def get_refresh_session(self, token_hash: str):
    return await self.session.find_one({
      "token_hash": token_hash,
      "expires_at": {"$gt": datetime.now(timezone.utc)},
    })

  async def delete_refresh_session(self, token_hash: str):
    await self.session.delete_one({
      "token_hash": token_hash,
    })