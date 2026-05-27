from dataclasses import dataclass
from typing import Optional


@dataclass
class Channel:
    id: int
    name: str
    telegram_channel_id: int
    channel_type: str
    visibility: str
    owner_user_id: Optional[int]
    created_by_admin: int
    created_at: Optional[str] = None
