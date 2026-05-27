import json

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup
)


def build_pagination_keyboard(
    query,
    current_page,
    has_next,
    filters=None
):
    """
    Build Prev/Next buttons.

    Callback data format:  page:<page>:<payload_json>
    where payload_json = {"q": query, "f": filters}

    Storing query inside JSON eliminates all colon-ambiguity
    in the query string — no positional string parsing needed.
    """

    payload = json.dumps({
        "q": query,
        "f": filters or {}
    })

    keyboard = []
    row = []

    if current_page > 1:
        row.append(
            InlineKeyboardButton(
                "⬅ Previous",
                callback_data=(
                    f"page:{current_page - 1}:{payload}"
                )
            )
        )

    if has_next:
        row.append(
            InlineKeyboardButton(
                "Next ➡",
                callback_data=(
                    f"page:{current_page + 1}:{payload}"
                )
            )
        )

    if row:
        keyboard.append(row)

    return InlineKeyboardMarkup(keyboard)