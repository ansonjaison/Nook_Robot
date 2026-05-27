from functools import wraps

from core.logger import logger


def log_update(func):
    """
    Decorator — logs every incoming handler call with
    user ID, username, and the message text or callback data.
    """

    @wraps(func)
    async def wrapper(update, context):

        user = update.effective_user
        user_info = (
            f"{user.id} (@{user.username})"
            if user
            else "unknown"
        )

        if update.message and update.message.text:
            action = f"message: {update.message.text[:80]}"
        elif update.callback_query:
            action = f"callback: {update.callback_query.data}"
        else:
            action = "update (no text)"

        logger.info(
            f"[{func.__name__}] user={user_info} | {action}"
        )

        return await func(update, context)

    return wrapper
