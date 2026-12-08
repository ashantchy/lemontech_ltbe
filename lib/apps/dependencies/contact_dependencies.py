from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from lib.apps.adapters.database.mongodb import get_database
from lib.apps.adapters.repositories.contact_repository_impl import ContactRepositoryImpl

from lib.apps.applications.use_cases.contact import CreateContact, GetContacts, GetContactById, DeleteContact


def get_contact_repository(
  database: AsyncDatabase = Depends(get_database)
) -> ContactRepositoryImpl:
  return ContactRepositoryImpl(database["contacts"])

def get_create_contact_use_case(repository: ContactRepositoryImpl = Depends(get_contact_repository)) -> CreateContact:
  return CreateContact(repository)

def get_get_contact_use_case(repository: ContactRepositoryImpl = Depends(get_contact_repository)) -> GetContacts:
  return GetContacts(repository)

def get_get_contact_by_id_use_case(repository: ContactRepositoryImpl = Depends(get_contact_repository)) -> GetContactById:
  return GetContactById(repository)

def get_delete_contact_use_case(repository: ContactRepositoryImpl = Depends(get_contact_repository)) -> DeleteContact:
  return DeleteContact(repository)