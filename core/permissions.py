from config import (
    ADMIN_IDS
)

from database.users_repo import (
    get_user_by_telegram_id
)


def is_admin(user_id):

    return user_id in ADMIN_IDS


def is_allowed(user_id):

    if is_admin(user_id):
        return True

    user = get_user_by_telegram_id(
        user_id
    )

    return user is not None