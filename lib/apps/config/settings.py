import os
from dotenv import find_dotenv, load_dotenv

load_dotenv(find_dotenv())

class Settings:
  APP_NAME: str = os.getenv("APP_NAME", "Contact API")
  # MONGO_URI: str = os.getenv("MONGODB_URI")or os.getenv(
  #   "MONGO_URI",
  #   "mongodb://localhost:27017",
  # )
  MONGO_URI = os.getenv("MONGODB_URI")
  DATABASE_NAME: str = os.getenv("DATABASE_NAME", "contact_db")
  API_PREFIX: str = os.getenv("API_PREFIX", "/api")
  
  API_SECRET_KEY = os.getenv("API_SECRET_KEY", "")
  
  @property
  def cors_origin(self) -> list[str]:
    raw_origins = os.getenv(
      "CORS_ORIGINS",
      "http://localhost:3000, http://127.0.0.1:3000, https://lemontechnepal.com, https://lemontechltbe.vercel.app",
    )
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
  
settings = Settings()