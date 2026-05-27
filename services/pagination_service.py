def calculate_pagination(
    page,
    page_size
):

    offset = (
        (page - 1)
        * page_size
    )

    return {
        "limit": page_size,
        "offset": offset
    }