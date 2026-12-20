import hmac
import jwt

from fastapi import APIRouter, Depends, HTTPException, Response, Request, status

from lib.apps.applications.dto.auth_dto import AdminCreateDTO, AdminLoginDTO

from lib.apps.applications.use_cases.auth_use_case import CreateAdmin, LoginAdmin, RefreshSession

from lib.apps.dependencies.auth_dependencies import (
  get_create_admin_use_case,
  get_login_admin_use_case,
  get_refresh_session_use_case,
  require_admin
)

from lib.apps.adapters.security.jwt import decode_token, hash_refresh_token

from lib.apps.config.settings import settings

from lib.apps.adapters.database.mongodb import get_database



router = APIRouter(
  prefix=("/auth"),
  tags=["Authentication"]
)

COOKIE_NAME = "auth_refresh_token"

def set_refresh_cookie(response: Response, token: str):
  response.set_cookie(
    key=COOKIE_NAME,
    value=token,
    httponly=True,
    secure=settings.COOKIE_SECURE,
    samesite="lax",
    max_age=int(settings.REFRESH_TOKEN_EXPIRE_DAYS) * 24 * 60 * 60,
    path="/api/auth"
  )
  
def admin_response(admin):
  return{
    "id": admin.id,
    "name": admin.name,
    "email": admin.email,
    "role": admin.role,
    "is_active": admin.is_active
  }
  
# ADMIN REGISTRATION
@router.post(
  "/admins",
  status_code= status.HTTP_201_CREATED,
  dependencies=[Depends(require_admin)]
)
async def create_admin(
  paylod: AdminCreateDTO, 
  use_case: CreateAdmin = Depends(get_create_admin_use_case)
):
  try:
    admin = await use_case.execute(paylod)

    return {
      "success": True,
      "message": "Administrator created successfully",
      "data": admin_response(admin)
    }
  except ValueError as error:
    raise HTTPException(
      status_code=status.HTTP_409_CONFLICT,
      detail=str(error)
    )
    
# ADMIN LOGIN
@router.post("/login")
async def login(
  payload: AdminLoginDTO,
  response: Response, 
  use_case: LoginAdmin = Depends(get_login_admin_use_case)
):
  try:
    result = await use_case.execute(
      email=str(payload.email),
      password=payload.password
    )
    
    set_refresh_cookie(response, result["refresh_token"])
    
    return {
      "success": True,
      "access_token": result["access_token"],
      "token_type": "bearer",
      "admin": admin_response(result["admin"])

    }
    
  except ValueError:
    raise HTTPException(
      status_code=status.HTTP_401_UNAUTHORIZED,
      detail="Invalid email or password"
    )
    
# REFRESH ACCESS TOKEN
@router.post("/refresh")
async def refresh(
  request: Request,
  response: Response,
  use_case: RefreshSession = Depends(get_refresh_session_use_case)
):
  refresh_token = request.cookies.get(COOKIE_NAME)
  
  if not refresh_token:
    raise HTTPException(
      status_code=status.HTTP_401_UNAUTHORIZED,
      detail="Refresh token missing"
    )
    
  try: 
    result = await use_case.execute(refresh_token)
    
    set_refresh_cookie(response, result["refresh_token"])
    
    return{
      "success": True,
      "access_token": result["access_token"],
      "token_type": "bearer",
      "admin": admin_response(result["admin"])
    }
    
  except (ValueError, jwt.InvalidTokenError):
    response.delete_cookie(
      COOKIE_NAME,
      path="/api/auth"
    )
    
  raise HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Invalid or expired refresh session"
  )
  
  
# LOGOUT
@router.post("/logout")
async def logout(
  request: Request, 
  response: Response,
  database = Depends(get_database)
):
  refresh_token = request.cookies.get(COOKIE_NAME)
  
  if refresh_token:
    try:
      payload = decode_token(refresh_token)
      
      if payload.get("type") == "refresh":
        await database["admin_refresh_sessions"].delete_one({
          "token_hash":hash_refresh_token(refresh_token)
        })
        
    except jwt.InvalidTokenError:
      pass
    
    response.delete_cookie(
      COOKIE_NAME,
      path="/api/auth"
    )
    
    return {
      "success": True,
      "message": "Logged out successfully"
    }
    
# CURRENT ADMIN
@router.get("/me")
async def get_me(admin=Depends(require_admin)):
  return{
    "success": True,
    "data": admin_response(admin)
  }

