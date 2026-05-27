from database.channels_repo import (
    create_channel,
    get_available_channels,
    get_channel_by_id
)


def add_private_channel(
    name,
    telegram_channel_id,
    owner_user_id
):
    """
    Returns (True, None) on success,
            (False, "already_registered") on duplicate.
    """
    return create_channel(
        name=name,
        telegram_channel_id=telegram_channel_id,
        channel_type="user",
        visibility="private",
        owner_user_id=owner_user_id,
        created_by_admin=0
    )


def add_shared_channel(
    name,
    telegram_channel_id
):
    """
    Returns (True, None) on success,
            (False, "already_registered") on duplicate.
    """
    return create_channel(
        name=name,
        telegram_channel_id=telegram_channel_id,
        channel_type="system",
        visibility="shared",
        created_by_admin=1
    )


def fetch_available_channels(user_id):
    return get_available_channels(user_id)


def fetch_channel(channel_id):
    return get_channel_by_id(channel_id)