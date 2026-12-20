from dataclasses import dataclass
from datetime import datetime

@dataclass
class Admin:
  id: str
  name: str
  email: str
  password_hash: str
  role: str
  is_active: bool
  created_at: datetime
  