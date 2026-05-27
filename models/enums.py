from enum import Enum


class ChannelVisibility(str, Enum):
    SHARED = "shared"
    PRIVATE = "private"


class ChannelType(str, Enum):
    SYSTEM = "system"
    USER = "user"


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"


class FileType(str, Enum):
    DOCUMENT = "document"
    PHOTO = "photo"
    VIDEO = "video"


class SortOrder(str, Enum):
    NEWEST = "newest"
    OLDEST = "oldest"
    LARGEST = "largest"
