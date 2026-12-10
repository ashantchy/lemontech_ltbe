from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from lib.apps.adapters.database.mongodb import get_database
from lib.apps.adapters.repositories.blog_repository_impl import BlogRepositoryImpl

from lib.apps.applications.use_cases.blog_use_case import CreateBlog, GetBlogs, GetBlogBySlug, UpdateBlog, DeleteBlog

def get_blog_repository(
  database: AsyncDatabase = Depends(get_database)
):
  return BlogRepositoryImpl(database["blogs"])

def get_create_blog_use_case(
  repository = Depends(get_blog_repository)
):
  return CreateBlog(repository)

def get_blogs_use_case(repository = Depends(get_blog_repository)):
  return GetBlogs(repository)

def get_blog_by_slug_use_case(repository=Depends(get_blog_repository)):
  return GetBlogBySlug(repository)

def get_update_blog_use_case(repository = Depends(get_blog_repository)):
  return UpdateBlog(repository)

def get_delete_blog_use_case(repository=Depends(get_blog_repository)):
  return DeleteBlog(repository)