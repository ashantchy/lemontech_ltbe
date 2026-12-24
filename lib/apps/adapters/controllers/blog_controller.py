from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse

from lib.apps.applications.dto.blog_dto import BlogCreateDTO, BlogUpdateDTO, BlogResponseDTO
from lib.apps.applications.use_cases.blog_use_case import CreateBlog, GetBlogs, GetBlogBySlug, UpdateBlog, DeleteBlog

from lib.apps.dependencies.blog_dependencies import get_create_blog_use_case, get_blogs_use_case, get_blog_by_slug_use_case, get_update_blog_use_case, get_delete_blog_use_case

from lib.apps.adapters.security.api_key import verify_api_key

router = APIRouter(
  prefix="/blogs",
  tags=["Blogs"]
)

def to_reponse(blog) -> dict:
  return {
    "id": str(blog.id) if blog.id is not None else "",
    "slug": blog.slug,
    "title": blog.title,
    "excerpt": blog.excerpt,
    "category": blog.category,
    "readTime": blog.read_time,
    "date" : blog.date,
    "author": {
      "name": blog.author.name,
      "role": blog.author.role
    },
    "featured": blog.featured,
    "tags": blog.tags,
    "content": blog.content,
    "imageUrl": blog.image_url,
  }
  
# CREATE BLOG
@router.post(
  "",
  response_model=BlogResponseDTO,
  status_code=status.HTTP_201_CREATED,
  dependencies=[Depends(verify_api_key)]
)
async def create_blog(
  payload: BlogCreateDTO,
  use_case: CreateBlog = Depends(get_create_blog_use_case)
):
  try:
    blog = await use_case.execute(payload)
    return to_reponse(blog)
  except ValueError as error:
    raise HTTPException(
      status_code=status.HTTP_409_CONFLICT,
      detail=str(error)
    )
    
# GET ALL BLOGS
@router.get("")
async def get_blogs(
  search: str | None = Query(default=None),
  category: str | None = Query(default=None),
  featured: bool | None = Query(default=None),
  use_case: GetBlogs = Depends(get_blogs_use_case)
):
  blogs = await use_case.execute(
    search=search,
    category=category,
    featured=featured
  )
  
  return {
    "success": True,
    "total": len(blogs),
    "data": [to_reponse(blog) for blog in blogs]
  }
  
  
# GET BLOG BY SLUG
@router.get("/{slug}", response_model=BlogResponseDTO)
async def get_blog_by_slug(
  slug: str,
  use_case: GetBlogBySlug = Depends(get_blog_by_slug_use_case)
):
  blog = await use_case.execute(slug)
  
  if not blog: 
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND, 
      detail="Blog not found"
    )
  return to_reponse(blog)

# UPDATE BLOG
@router.put(
  "/{slug}",
  response_model=BlogResponseDTO,
  dependencies=[Depends(verify_api_key)]
)
async def update_blog(
  slug: str,
  payload: BlogUpdateDTO,
  use_case: UpdateBlog = Depends(get_update_blog_use_case)
):
  blog = await use_case.execute(slug, payload)
  
  if not blog:
    raise HTTPException(
      status_code= status.HTTP_404_NOT_FOUND,
      detail="Blog not found"
    )
  return to_reponse(blog)

# DELETE BLOG
@router.delete(
  "/{slug}",
  dependencies=[Depends(verify_api_key)]
)
async def delete_blog(
  slug: str,
  use_case: DeleteBlog = Depends(get_delete_blog_use_case),
):
  
  deleted = await use_case.execute(slug)
  
  if not deleted:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="Blog not found"
    )
    
  return {
    "success": True,
    "message": "Blog deleted successfully"
  }