import time
from functools import wraps
from collections import defaultdict


# Max commands per user per minute
RATE_LIMIT_COUNT = 15
RATE_LIMIT_WINDOW = 60  # seconds

_user_timestamps: dict = defaultdict(list)


def rate_limit(func):
    """
    Decorator — limits each user to RATE_LIMIT_COUNT
    handler calls per RATE_LIMIT_WINDOW seconds.
    """

    @wraps(func)
    async def wrapper(update, context):

        user = update.effective_user

        if not user:
            return await func(update, context)

        user_id = user.id
        now = time.time()

        # Evict timestamps outside the current window
        _user_timestamps[user_id] = [
            t for t in _user_timestamps[user_id]
            if now - t < RATE_LIMIT_WINDOW
        ]

        if len(_user_timestamps[user_id]) >= RATE_LIMIT_COUNT:

            if update.message:
                await update.message.reply_text(
                    "⏳ You're sending too many requests. "
                    "Please wait a moment."
                )
            elif update.callback_query:
                await update.callback_query.answer(
                    "Too many requests. Please wait.",
                    show_alert=True
                )

            return

        _user_timestamps[user_id].append(now)

        return await func(update, context)

    return wrapper
