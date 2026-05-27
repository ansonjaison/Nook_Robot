from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters
)

from config import BOT_TOKEN

from database.schema import initialize_database

from handlers.common import (
    start_command,
    help_command,
    recent_command,
    about_command
)

from handlers.uploads import (
    handle_document,
    handle_photo,
    handle_video
)

from handlers.search import find_command

from handlers.channels import (
    add_private_channel_command,
    channels_command
)

from handlers.admin import (
    add_shared_channel_command,
    add_user_command,
    remove_user_command,
    users_command,
    export_command
)

from handlers.stats import stats_command

from handlers.tags import (
    tag_command,
    findtag_command
)

from handlers.text_input import handle_text_input
from handlers.file_commands import delete_command, edit_command

from callbacks.upload_callbacks import (
    handle_upload_channel_callback,
    handle_caption_callback
)

from callbacks.pagination_callbacks import handle_pagination_callback
from callbacks.confirm_callbacks import handle_confirm_delete_callback

from core.logger import logger


def register_handlers(app):

    # ── Core commands ──────────────────────────────────────────
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("about", about_command))
    app.add_handler(CommandHandler("recent", recent_command))

    # ── File upload handlers ───────────────────────────────────
    app.add_handler(MessageHandler(
        filters.Document.ALL, handle_document
    ))
    app.add_handler(MessageHandler(
        filters.PHOTO, handle_photo
    ))
    app.add_handler(MessageHandler(
        filters.VIDEO, handle_video
    ))

    # ── Plain text (caption capture / edit flow) ───────────────
    # Registered after command handlers — won't swallow commands
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_text_input
    ))

    # ── Search ─────────────────────────────────────────────────
    app.add_handler(CommandHandler("find", find_command))

    # ── Tags ───────────────────────────────────────────────────
    app.add_handler(CommandHandler("tag", tag_command))
    app.add_handler(CommandHandler("findtag", findtag_command))

    # ── Channels ───────────────────────────────────────────────
    app.add_handler(CommandHandler("channels", channels_command))
    app.add_handler(CommandHandler(
        "addprivatechannel", add_private_channel_command
    ))

    # ── Admin ──────────────────────────────────────────────────
    app.add_handler(CommandHandler(
        "addsharedchannel", add_shared_channel_command
    ))
    app.add_handler(CommandHandler("adduser", add_user_command))
    app.add_handler(CommandHandler("removeuser", remove_user_command))
    app.add_handler(CommandHandler("users", users_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(CommandHandler("export", export_command))

    # ── File management commands (reply-based) ─────────────────
    app.add_handler(CommandHandler("delete", delete_command))
    app.add_handler(CommandHandler("edit", edit_command))

    # ── Callbacks ──────────────────────────────────────────────
    # caption: must be before upload_channel: so caption buttons are caught first
    app.add_handler(CallbackQueryHandler(
        handle_caption_callback,
        pattern=r"^caption:"
    ))
    app.add_handler(CallbackQueryHandler(
        handle_upload_channel_callback,
        pattern=r"^upload_channel:"
    ))
    app.add_handler(CallbackQueryHandler(
        handle_pagination_callback,
        pattern=r"^page:"
    ))
    app.add_handler(CallbackQueryHandler(
        handle_confirm_delete_callback,
        pattern=r"^confirm_delete:"
    ))


def main():

    logger.info("Initializing database...")
    initialize_database()

    logger.info("Starting Nook...")

    # Standard build — no job-queue extras required
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    register_handlers(app)

    logger.info("Bot started. Polling...")
    print("Nook is running...")

    app.run_polling()


if __name__ == "__main__":
    main()