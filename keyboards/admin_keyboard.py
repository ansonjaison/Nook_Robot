from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup
)


def build_admin_keyboard():

    keyboard = [
        [
            InlineKeyboardButton(
                "📁 Channels",
                callback_data="admin_channels"
            )
        ],
        [
            InlineKeyboardButton(
                "👥 Users",
                callback_data="admin_users"
            )
        ],
        [
            InlineKeyboardButton(
                "📊 Stats",
                callback_data="admin_stats"
            )
        ]
    ]

    return InlineKeyboardMarkup(
        keyboard
    )