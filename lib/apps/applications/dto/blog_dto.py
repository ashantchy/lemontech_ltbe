from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from typing import Optional


class BlogAuthorDTO(BaseModel):
  name: str = Field(min_length=2, max_length=100)
  role: str = Field(min_length=2, max_length=100)
  
class BlogCreateDTO(BaseModel):
  model_config = ConfigDict(populate_by_name=True)
  
  slug: str = Field(min_length=3, max_length=150)
  title: str = Field(min_length=5, max_length=200)
  excerpt: str = Field(min_length=10, max_length=500)
  category: str
  readTime: str
  date: str
  author: BlogAuthorDTO
  featured: bool = False
  tags: list[str] = Field(default_factory=list)
  content: list[str] = Field(min_length=1)
  image_url: HttpUrl | None = Field(default=None, alias="imageUrl")
  
class BlogUpdateDTO(BaseModel):
  model_config = ConfigDict(populate_by_name=True)
  
  title: str = Field(min_length=5, max_length=200)
  excerpt: str = Field(min_length=10, max_length=500)
  category: str
  readTime: str
  date: str
  author: BlogAuthorDTO
  featured: bool = False
  tags: list[str] = Field(default_factory=list)
  content: list[str] = Field(min_length=1)
  image_url: HttpUrl | None = Field(default=None, alias="imageUrl")
  
  
class BlogResponseDTO(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    slug: str
    title: str
    excerpt: str
    category: str
    readTime: str
    date: str
    author: BlogAuthorDTO
    featured: bool = False
    tags: list[str]
    content: list[str]
    image_url: HttpUrl | None = Field(default=None, alias="imageUrl")