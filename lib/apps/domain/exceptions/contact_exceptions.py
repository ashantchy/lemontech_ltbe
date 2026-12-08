class ContactNotFoundError(Exception):
  def __init__(self, contact_id: str):
    self.contact_id = contact_id
    super().__init__(f"Contact {contact_id} was not found.")