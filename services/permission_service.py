from core.permissions import (
    is_admin
)


def can_access_channel(
    user_id,
    channel
):

    if is_admin(user_id):
        return True

    if channel["visibility"] == "shared":
        return True

    if (
        channel["owner_user_id"]
        == user_id
    ):
        return True

    return False