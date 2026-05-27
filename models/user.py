from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    id: int
    telegram_user_id: int
    username: Optional[str]
    role: str
    created_at: Optional[str] = None
