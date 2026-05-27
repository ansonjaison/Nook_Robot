from datetime import datetime


def format_datetime(value):

    try:

        dt = datetime.fromisoformat(
            value
        )

        return dt.strftime(
            "%d %b %Y %I:%M %p"
        )

    except:

        return value


def safe_username(user):

    if user.username:
        return user.username

    return str(user.id)