from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from lib.apps.adapters.database.mongodb import close_mongo, connect_mongo
from lib.apps.adapters.controllers.contact_controller import router as contact_router
from lib.apps.config.settings import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
  await connect_mongo()
  yield
  await close_mongo()
  
app = FastAPI(
  title = settings.APP_NAME,
  description="Contact management API build with FastAPI, MongoDB, and Clean Architecture.",
  version="1.0.0",
  lifespan=lifespan
)

app.add_middleware(
  CORSMiddleware,
  allow_origins=settings.cors_origin,
  allow_credentials=True,
  allow_methods=["POST", "GET"],
  allow_headers=["Content-Type", "Authorization"],
)

app.include_router(contact_router, prefix=settings.API_PREFIX)

@app.get("/health", tags=["Health"])
async def health_check():
  return {"status": "ok"}