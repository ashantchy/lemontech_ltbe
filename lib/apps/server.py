from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from lib.apps.adapters.database.mongodb import close_mongo, connect_mongo
from lib.apps.config.settings import settings

# ADD ROUTERS
from lib.apps.adapters.controllers.contact_controller import router as contact_router
from lib.apps.adapters.controllers.blog_controller import router as blog_router
from lib.apps.adapters.controllers.auth_controller import router as auth_router

@asynccontextmanager
async def lifespan(app: FastAPI):
  await connect_mongo()
  yield
  await close_mongo()
  
app = FastAPI(
  title = settings.APP_NAME,
  description="LemonTechNepal management API build with FastAPI, MongoDB, and Clean Architecture.",
  version="1.0.0",
  lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin,
    allow_origin_regex=None,  # set a regex here to allow Vercel preview URLs
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=[],        # response headers your frontend JS needs to read
    max_age=600,              # seconds the browser caches the preflight
)

# IMPLEMENT ROUTERS
app.include_router(contact_router, prefix=settings.API_PREFIX)
app.include_router(blog_router, prefix=settings.API_PREFIX)
app.include_router(auth_router, prefix=settings.API_PREFIX)

@app.get("/health", tags=["Health"])
async def health_check():
  return {"status": "ok"}