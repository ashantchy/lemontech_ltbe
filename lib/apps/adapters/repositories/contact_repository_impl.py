from datetime import datetime, timezone
from bson.objectid import ObjectId
from pymongo.asynchronous.collection import AsyncCollection

from lib.apps.domain.entities.contact import Contact
from lib.apps.domain.repositories.contact_repository import ContactRepository

class ContactRepositoryImpl(ContactRepository):
  def __init__(self, collection: AsyncCollection):
    self._collection = collection
    
  @staticmethod
  def _to_entity(document: dict | None ) -> Contact | None:
    if document is None:
      return None
    
    created_at = document.get("created_at") or datetime.now(timezone.utc)
    if created_at.tzinfo is None:
      created_at = created_at.replace(tzinfo=timezone.utc)
      
    return Contact(
      id = str(document["_id"]),
      name = document["name"],
      email = document["email"],
      phone = document["phone"],
      subject= document["subject"],
      message = document["message"],
      created_at = created_at,
    )
  
  async def create(self, contact: Contact) -> Contact:
    document = {
      "name" : contact.name, 
      "email" : contact.email,
      "phone" : contact.phone,
      "subject" : contact.subject, 
      "message" : contact.message,
      "created_at" : contact.created_at,
    }
    result = await self._collection.insert_one(document)
    contact.id = str(result.inserted_id)
    return contact
  
  async def get_all(self, limit: int = 100) -> list[Contact]:
    cursor = self._collection.find().sort("created_at", -1).limit(limit)
    documents = await cursor.to_list(length=limit)
    return [
        entity
        for document in documents
        if (entity := self._to_entity(document)) is not None
    ]
  
  async def get_by_id(self, contact_id: str) -> Contact | None:
    if not ObjectId.is_valid (contact_id):
      return None
    document = await self._collection.find_one({"_id": ObjectId(contact_id)})
    return self._to_entity(document)
    
  async def delete(self, contact_id: str) -> bool:
    if not ObjectId.is_valid(contact_id):
      return False
    
    result = await self._collection.delete_one({"_id": ObjectId(contact_id)})
    return result.deleted_count == 1