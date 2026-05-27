from database.users_repo import (
    create_user,
    get_user_by_telegram_id
)

from core.constants import (
    ROLE_ADMIN,
    ROLE_USER
)

from core.permissions import (
    is_admin
)


def ensure_user_exists(user):

    existing = get_user_by_telegram_id(
        user.id
    )

    if existing:
        return existing

    role = (
        ROLE_ADMIN
        if is_admin(user.id)
        else ROLE_USER
    )

    create_user(
        telegram_user_id=user.id,
        username=user.username,
        role=role
    )

    return get_user_by_telegram_id(
        user.id
    )