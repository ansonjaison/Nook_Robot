def is_valid_channel_id(value):

    try:

        value = int(value)

        return str(value).startswith("-100")

    except:

        return False


def is_valid_search_query(query):

    if not query:
        return False

    if len(query.strip()) < 2:
        return False

    return True