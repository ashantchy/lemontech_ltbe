import certifi
from pymongo import AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase

from lib.apps.config.settings import settings

_client: AsyncMongoClient | None = None
_database: AsyncDatabase | None = None


async def connect_mongo() -> None:
  global _client, _database

  _client = AsyncMongoClient(
    settings.MONGO_URI,
    tlsCAFile=certifi.where(),
  )
  # Force a connection check during application startup
  await _client.admin.command("ping")
  _database = _client[settings.DATABASE_NAME]
  print("MongoDB connected successfully.")


async def close_mongo() -> None:
  global _client, _database

  if _client is not None:
    await _client.close()
  _client = None
  _database = None


def get_database() -> AsyncDatabase:
  if _database is None:
    raise RuntimeError("MongoDB is not initialized. Check application lifespan.")
  return _database


def get_databse() -> AsyncDatabase:
  return get_database()