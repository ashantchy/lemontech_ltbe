from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional


@dataclass
class Contact:
  name: str
  email: str
  phone: str
  subject: str
  message: str
  id: Optional[str] = None
  created_at: datetime = datetime.min.replace(tzinfo=timezone.utc)