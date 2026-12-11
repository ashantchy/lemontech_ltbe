from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, EmailStr, Field

from lib.apps.domain.entities.contact import Contact
from lib.apps.domain.exceptions.contact_exceptions import ContactNotFoundError

from lib.apps.applications.dto.contact_dto import CreateContactDTO

from lib.apps.applications.use_cases.contact import CreateContact, GetContacts, GetContactById, DeleteContact

from lib.apps.dependencies.contact_dependencies import get_create_contact_use_case, get_get_contact_use_case, get_get_contact_by_id_use_case, get_delete_contact_use_case

from lib.apps.adapters.security.api_key import verify_api_key

router = APIRouter(
  prefix="/contact",
  tags=["Contacts"]
  )


class ContactCreateRequest(BaseModel):
  name: str = Field(..., min_length=2, max_length=100)
  email: EmailStr
  phone: str = Field(..., min_length=7, max_length=14)
  subject: str = Field(..., min_length=2, max_length=200)
  message: str = Field(..., min_length=5, max_length=300)
  
class ContactResponse(BaseModel):
  model_config = ConfigDict(from_attributes=True)
  
  id: str 
  name: str
  email: EmailStr
  phone: str
  subject: str
  message: str
  created_at: datetime
  
def _to_response(contact: Contact) -> ContactResponse:
  if contact.id is None:
    raise HTTPException(
      status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
      detail="Contact id is missing"
    )
  return ContactResponse(
    id = contact.id,
    name = contact.name,
    email = contact.email,
    phone = contact.phone,
    subject = contact.subject,
    message = contact.message,
    created_at = contact.created_at
  )
  
@router.post(
  "",
  response_model=ContactResponse,
  status_code=status.HTTP_201_CREATED,
  summary="Sumbit a contact message",
)
async def create_contact(
  payload: ContactCreateRequest,
  use_case: CreateContact = Depends(get_create_contact_use_case)
):
  dto = CreateContactDTO(**payload.model_dump())
  contact = await use_case.execute(dto)
  return _to_response(contact)

@router.get(
  "",
  response_model=list[ContactResponse],
  summary="Get contact messages",
  dependencies=[Depends(verify_api_key)]

)
async def get_contacts(
  limit: int = Query(default=100, ge=1, le=100),
  use_case: GetContacts = Depends(get_get_contact_use_case)
):
  contacts = await use_case.execute(limit=limit)
  return [_to_response(contact) for contact in contacts]

@router.get(
  "/{contact_id}",
  response_model=ContactResponse,
  summary="Get a contact by ID",
  dependencies=[Depends(verify_api_key)]

)
async def get_contact_by_id(
  contact_id: str, 
  use_case: GetContactById = Depends(get_get_contact_by_id_use_case)
):
  try:
    contact = await use_case.execute(contact_id)
    return _to_response(contact)
  except ContactNotFoundError:
    raise HTTPException(
      status_code= status.HTTP_404_NOT_FOUND, 
      detail="Contact not found"
    )
    
@router.delete(
  "/{contact_id}",
  status_code=status.HTTP_204_NO_CONTENT,
  summary="Delete a contact",
  dependencies=[Depends(verify_api_key)]

)
async def delete_contact(
  contact_id: str,
  use_case: DeleteContact = Depends(get_delete_contact_use_case)
):
  try:
    await use_case.execute(contact_id)
  except ContactNotFoundError:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="Contact not found",
    )
  return Response(status_code=status.HTTP_204_NO_CONTENT)