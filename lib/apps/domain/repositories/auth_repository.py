from abc import ABC, abstractmethod
from typing import Optional

from lib.apps.domain.entities.admin import Admin

class AuthRepository(ABC):
  @abstractmethod
  async def create_admin(self, admin: Admin) -> Admin:
    pass
  
  @abstractmethod
  async def get_by_email(self, email:str) -> Optional[Admin]:
    pass
  
  @abstractmethod
  async def get_by_id(self, admin_id: str) -> Optional[Admin]:
    pass
  
  @abstractmethod
  async def save_refresh_session(
    self,
    admin_id: str, 
    token_hash: str,
    expires_at
  ):
    pass
  
  @abstractmethod
  async def get_refresh_session(self, token_hash: str):
    pass
  
  @abstractmethod
  async def delete_refresh_session(self, token_hash: str):
    pass