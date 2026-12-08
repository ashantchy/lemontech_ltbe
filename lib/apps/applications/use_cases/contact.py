from datetime import datetime, timezone

from lib.apps.domain.entities.contact import Contact
from lib.apps.domain.repositories.contact_repository import ContactRepository
from lib.apps.applications.dto.contact_dto import CreateContactDTO

from lib.apps.domain.exceptions.contact_exceptions import ContactNotFoundError

# Create Contact
class CreateContact:
  def __init__(self, repository: ContactRepository):
    self._repository = repository
    
  async def execute(self, data: CreateContactDTO) -> Contact:
    contact = Contact(
      name = data.name.strip(),
      email = data.email.lower(),
      phone = data.phone.strip(),
      subject= data.subject.strip(),
      message= data.message.strip(),
      created_at=datetime.now(timezone.utc)
    )
    return await self._repository.create(contact)
  
# Get Contact By ID
class GetContactById:
  def __init__(self, repository: ContactRepository):
    self._repository = repository
    
  async def execute(self, contact_id: str) -> Contact:
    contact = await self._repository.get_by_id(contact_id)
    if contact is None:
      raise ContactNotFoundError(contact_id)
    return contact
  
# Get Contacts
class GetContacts:
  def __init__(self, repository: ContactRepository):
    self._repository = repository
    
  async def execute(self, limit: int = 100) -> list[Contact]:
    safe_limit = max(1, min(limit,100))
    return await self._repository.get_all(limit=safe_limit)
  
# Delete Contact
class DeleteContact:
  def __init__(self, repository: ContactRepository):
    self._repository = repository
    
  async def execute(self, contact_id: str) -> None:
    deleted = await self._repository.delete(contact_id)
    if not deleted:
      raise ContactNotFoundError(contact_id)
    
