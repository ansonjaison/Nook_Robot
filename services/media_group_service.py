from cache.media_groups import media_group_cache


def add_media_group_item(media_group_id, item):

    if media_group_id not in media_group_cache:
        media_group_cache[media_group_id] = []

    media_group_cache[media_group_id].append(item)


def get_media_group_items(media_group_id):

    return media_group_cache.get(
        media_group_id,
        []
    )


def clear_media_group(media_group_id):

    if media_group_id in media_group_cache:
        del media_group_cache[media_group_id]


def media_group_exists(media_group_id):
    return media_group_id in media_group_cache