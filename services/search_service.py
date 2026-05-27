from database.uploads_repo import search_user_uploads
from core.constants import UPLOAD_PAGE_SIZE


def search_files(
    user_id,
    query,
    page=1,
    file_type=None,
    channel_name=None,
    date_from=None,
    date_to=None,
    sort="newest",
    owner_filter=None
):
    """
    Paginated search with optional filters passed through
    to the repository layer.
    """

    offset = (page - 1) * UPLOAD_PAGE_SIZE

    return search_user_uploads(
        user_id=user_id,
        query=query,
        limit=UPLOAD_PAGE_SIZE,
        offset=offset,
        file_type=file_type,
        channel_name=channel_name,
        date_from=date_from,
        date_to=date_to,
        sort=sort,
        owner_filter=owner_filter
    )


def get_recent(user_id, limit=5):
    """Return the most recent uploads visible to user_id."""

    from database.uploads_repo import get_recent_uploads
    return get_recent_uploads(user_id, limit)