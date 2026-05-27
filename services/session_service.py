import time
from typing import Optional

from cache.sessions import upload_sessions
from core.logger import logger


SESSION_TTL_SECONDS = 600  # 10 minutes


def set_session(user_id: int, data: dict) -> None:
    """Store a session with a creation timestamp for TTL tracking."""
    upload_sessions[user_id] = {
        **data,
        "_created_at": time.time()
    }


def get_session(user_id: int) -> Optional[dict]:
    """
    Return the session for user_id, or None if absent or expired.
    Expired sessions are evicted on access (lazy TTL).
    """
    session = upload_sessions.get(user_id)

    if session is None:
        return None

    age = time.time() - session.get("_created_at", 0)

    if age > SESSION_TTL_SECONDS:
        del upload_sessions[user_id]
        logger.info(f"Session for user {user_id} expired and evicted.")
        return None

    return session


def clear_session(user_id: int) -> None:
    """Remove the session for user_id."""
    upload_sessions.pop(user_id, None)
