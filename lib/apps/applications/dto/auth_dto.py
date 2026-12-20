from pydantic import BaseModel, EmailStr, Field, ConfigDict

class AdminCreateDTO(BaseModel):
  name: str = Field(min_length=2, max_length=100)
  email: EmailStr
  password: str = Field(min_length=8, max_length=128)
  
class AdminLoginDTO(BaseModel):
  email: EmailStr
  password: str = Field(min_length=1, max_length=128)
  
class AdminResponseDTO(BaseModel):
  model_config = ConfigDict(from_attributes=True)
  
  id: str
  name: str
  email: EmailStr
  role: str
  is_active: bool
  
class LoginResponseDTO(BaseModel):
  access_token: str
  token_type: str = "bearer"
  admin: AdminResponseDTO
  
  
class MessageResponseDTO(BaseModel):
  success: bool
  message: str