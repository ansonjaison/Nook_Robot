from telegram import (
    ReplyKeyboardMarkup
)


def build_upload_keyboard():

    keyboard = [
        ["📄 Upload Document"],
        ["🖼 Upload Photo"],
        ["🎥 Upload Video"]
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )