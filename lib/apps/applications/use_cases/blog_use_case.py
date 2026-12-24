from lib.apps.domain.entities.blogs import Blog, BlogAuthor
from lib.apps.domain.repositories.blog_repository import BlogRepository

from lib.apps.applications.dto.blog_dto import BlogCreateDTO, BlogUpdateDTO, BlogResponseDTO


class CreateBlog:
  
  def __init__(self, repository: BlogRepository):
    self._repository = repository
    
  async def execute(self, data: BlogCreateDTO) -> Blog:
    blog = Blog(
      slug=data.slug,
      title=data.title,
      excerpt=data.excerpt,
      category=data.category,
      read_time=data.readTime,
      date=data.date,
      author=BlogAuthor(
        name=data.author.name,
        role=data.author.role
      ),
      featured=data.featured,
      tags=data.tags,
      content=data.content,
      image_url=str(data.image_url) if data.image_url is not None else None,
    )
    return await self._repository.create(blog)
  
class GetBlogs:
  def __init__(self, repository: BlogRepository):
    self._repository = repository
    
  async def execute(
    self,
    search=None,
    category=None,
    featured=None
  ):
    return await self._repository.get_all(
      search=search,
      category=category,
      featured=featured
    )
    
class GetBlogBySlug:
  
  def __init__(self, repository: BlogRepository):
    self._repository = repository
    
  async def execute(self, slug: str):
    return await self._repository.get_by_slug(slug)
  
class UpdateBlog:
  
  def __init__(self, repository: BlogRepository):
    self._repository = repository
    
  async def execute(
    self,
    slug: str,
    data: BlogUpdateDTO
  ):
    
    blog = Blog(
      slug=slug,
      title=data.title,
      excerpt = data.excerpt,
      category = data.category,
      read_time = data.readTime,
      date = data.date,
      author = BlogAuthor(
        name=data.author.name,
        role=data.author.role
      ),
      featured = data.featured,
      tags = data.tags,
      content = data.content,
      image_url=str(data.image_url) if data.image_url is not None else None
    )
    
    return await self._repository.update(slug, blog)
  
class DeleteBlog:
  def __init__(self, repository: BlogRepository):
    self._repository = repository
    
  async def execute(self, slug: str) -> bool:
    return await self._repository.delete(slug)