from abc import ABC, abstractmethod
from typing import Optional

from lib.apps.domain.entities.contact import Contact

class ContactRepository(ABC):
  
  @abstractmethod
  async def create(self, contact: Contact) -> Contact:
    raise NotImplementedError
  
  @abstractmethod
  async def get_all(self, limit: int = 100) -> list[Contact]:
    raise NotImplementedError
  
  @abstractmethod
  async def get_by_id(self, contact_id: str) -> Optional[Contact]:
    raise NotImplementedError
  
  @abstractmethod
  async def delete(self, contact_id: str) -> bool:
    raise NotImplementedError