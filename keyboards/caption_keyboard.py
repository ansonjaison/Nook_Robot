from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup
)


def build_caption_prompt_keyboard():
    """
    Shown when a file arrives without a caption.
    Offers the user a chance to add one or skip.
    """
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "✏️ Add Caption",
                callback_data="caption:add"
            ),
            InlineKeyboardButton(
                "⏭ Skip",
                callback_data="caption:skip"
            )
        ]
    ])
