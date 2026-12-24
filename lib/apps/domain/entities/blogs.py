from dataclasses import dataclass
from typing import Optional

@dataclass
class BlogAuthor:
  name: str
  role: str
  
@dataclass
class Blog:
  slug: str
  title: str
  excerpt: str
  category: str
  read_time: str
  date: str
  author: BlogAuthor
  tags: list[str]
  content: list[str]
  featured: Optional[bool] = False
  image_url: str | None = None
  id: Optional[str] = None

  
  