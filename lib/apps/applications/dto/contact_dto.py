from dataclasses import dataclass

@dataclass(frozen=True)
class CreateContactDTO:
  name: str
  email: str
  phone: str
  subject: str
  message: str