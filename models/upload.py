from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class UploadFile:
    id: int
    upload_id: int
    filename: Optional[str]
    telegram_file_id: str
    mime_type: Optional[str]
    file_size: Optional[int]


@dataclass
class Upload:
    id: int
    user_id: int
    channel_id: int
    caption: Optional[str]
    file_type: str
    telegram_message_id: int
    media_group_id: Optional[str]
    created_at: Optional[str] = None
    files: List[UploadFile] = field(default_factory=list)
