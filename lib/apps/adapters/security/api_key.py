import secrets

from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader

from lib.apps.config.settings import settings

api_key_header = APIKeyHeader(
  name = "X-API-Key",
  auto_error=False
)

async def verify_api_key(
  api_key: str | None = Security(api_key_header)
):
  if not settings.API_SECRET_KEY:
    raise RuntimeError("API_SECRET_KEY is not configured")
  
  if not api_key or not secrets.compare_digest(
    api_key,
    settings.API_SECRET_KEY
  ):
    raise HTTPException(
      status_code=status.HTTP_401_UNAUTHORIZED, 
      detail="Invalid or missing API key"
    )
  return api_key