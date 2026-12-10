from abc import ABC, abstractmethod
from typing import Optional

from lib.apps.domain.entities.blogs import Blog, BlogAuthor

class BlogRepository(ABC):
  
  @abstractmethod
  async def create(self, blog: Blog) -> Blog:
    pass

  
  @abstractmethod
  async def get_all(
    self, 
    search: Optional[str] = None,
    category: Optional[str] = None,
    featured: Optional[bool] = None
  ) -> list[Blog]:
    pass
  
  @abstractmethod
  async def get_by_slug(self, slug: str) -> Optional[Blog]:
    pass
  
  @abstractmethod
  async def update(self, slug: str, blog: Blog) -> Optional[Blog]:
    pass
  
  @abstractmethod
  async def delete(self, slug: str) -> bool:
    pass