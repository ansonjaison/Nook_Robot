from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup
)


def build_channel_keyboard(
    channels
):

    keyboard = []

    for channel in channels:

        icon = (
            "🌍"
            if channel["visibility"]
            == "shared"
            else "🔒"
        )

        keyboard.append([
            InlineKeyboardButton(
                text=(
                    f"{icon} "
                    f"{channel['name']}"
                ),
                callback_data=(
                    f"upload_channel:"
                    f"{channel['id']}"
                )
            )
        ])

    return InlineKeyboardMarkup(
        keyboard
    )