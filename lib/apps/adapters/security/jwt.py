import jwt
import secrets

from datetime import datetime, timedelta, timezone
from lib.apps.config.settings import settings

def create_access_token(admin_id: str) -> str:
  
  expires_at = datetime.now(timezone.utc) + timedelta(
    minutes=int(settings.ACCESS_TOKEN_EXPIRE_MINUTES)
  )
  
  payload = {
    "sub" : admin_id,
    "type": "access",
    "jti" : secrets.token_urlsafe(16),
    "exp": expires_at
  }
  
  return jwt.encode(
    payload,
    settings.JWT_SECRET_KEY,
    algorithm= settings.JWT_ALGORITHM
  )
  
def create_refresh_token(admin_id: str):
  expires_at = datetime. now(timezone.utc) + timedelta(
    days = int(settings.REFRESH_TOKEN_EXPIRE_DAYS)
  )
  
  payload = {
    "sub" : admin_id,
    "type" : "refresh", 
    "jti" : secrets.token_urlsafe(32),
    "exp" : expires_at 
  }
  
  token = jwt.encode(
    payload, 
    settings.JWT_SECRET_KEY, 
    algorithm = settings.JWT_ALGORITHM
  )
  
  return token, expires_at

def decode_token(token: str):
  
  return jwt.decode(
    token,
    settings.JWT_SECRET_KEY,
    algorithms = [settings.JWT_ALGORITHM]
  )
  
def hash_refresh_token(token: str) -> str:
  import hashlib
  
  return hashlib.sha256(token.encode()).hexdigest()