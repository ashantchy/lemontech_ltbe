from typing import Optional
from pymongo.errors import DuplicateKeyError

from lib.apps.domain.entities.blogs import Blog, BlogAuthor
from lib.apps.domain.repositories.blog_repository import BlogRepository

class BlogRepositoryImpl(BlogRepository):
  
  def __init__(self, collection):
    self.collection = collection
    
  @staticmethod
  def _to_entity(data: dict) -> Blog:
    return Blog(
      id=str(data["_id"]) if data.get("_id") is not None else None,
      slug = data["slug"],
      title=data["title"],
      excerpt=data["excerpt"],
      category=data["category"],
      read_time=data["readTime"],
      date=data["date"],
      author=BlogAuthor(**data["author"]),
      featured=data.get("featured", False),
      image_url=data.get("imageUrl"),
      tags=data.get("tags", []),
      content=data.get("content", [])
    )
  
  @staticmethod
  def _to_document(blog: Blog) -> dict:
    return {
      "slug": blog.slug,
      "title": blog.title,
      "excerpt": blog.excerpt,
      "category": blog.category,
      "readTime": blog.read_time,
      "date": blog.date,
      "author": {
        "name": blog.author.name, 
        "role": blog.author.role
      },
      "featured": blog.featured,
      "imageUrl": blog.image_url,
      "tags": blog.tags,
      "content": blog.content
    }
  
  async def create(self, blog: Blog) -> Blog:
    document = self._to_document(blog)
    
    try:
      result = await self.collection.insert_one(document)
    except DuplicateKeyError:
      raise ValueError("A blog with this slug already exists")
    
    blog.id = str(result.inserted_id)
    return blog
  
  async def get_all(
    self, 
    search: Optional[str] = None,
    category: Optional[str] = None,
    featured: Optional[str] = None,
  ) -> list[Blog]:
    
    filters = {}
    
    if category:
      filters["category"] = {
        "$regex": f"^{category}$",
        "$options": "i"
      }
      
    if featured is not None:
      filters["featured"] = featured
      
    if search:
      filters["$or"] = [
        {"title": {"$regex":search,"$options": "i"}},
        {"excerpt": {"$regex":search, "$options": "i"}},
        {"tags": {"$regex":search, "$options": "i"}},
      ]
      
    cursor = self.collection.find(filters).sort("date", -1)
    documents = await cursor.to_list(length=100)
    
    return [
      self._to_entity(document)
      for document in documents
    ]
    
  async def get_by_slug(self, slug: str) -> Optional[Blog]:
    document = await self.collection.find_one({"slug": slug})
    if not document:
      return None
    
    return self._to_entity(document)
  
  
  async def update(self, slug: str, blog: Blog) -> Optional[Blog]:
    document = self._to_document(blog)
    document.pop("slug")
    
    result = await self.collection.update_one(
      {"slug": slug},
      {"$set": document}
    )
    
    if result.matched_count == 0:
      return None
    
    return await self.get_by_slug(slug)
  
  async def delete(self, slug: str) -> bool:
    result = await self.collection.delete_one({"slug": slug})
    
    return result.deleted_count == 1