import html
import random
from telegram import Update
from telegram.ext import ContextTypes

from services.session_service import get_session, clear_session
from services.channel_service import fetch_available_channels

from keyboards.channel_keyboard import build_channel_keyboard

from middleware.auth import require_auth
from middleware.rate_limit import rate_limit
from middleware.logging import log_update

from core.logger import logger

from database.uploads_repo import update_upload_caption
from handlers.file_commands import _apply_channel_caption_edit


@require_auth
@rate_limit
@log_update
async def handle_text_input(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    Catches any plain-text message (not a command).

    Handles two separate wait-states:
      1. awaiting_caption_text   — user is providing a caption for a new upload.
      2. awaiting_edit_caption   — user is providing a new caption for /edit.

    Any other plain text gets a funny nudge to send a file instead.
    """

    user_id = update.effective_user.id

    session = get_session(user_id)

    if not session:
        _IDLE_REPLIES = [
            "🧹 I’m a file archive bot, not a pen pal. Drop a file and we’re in business.",
            "💭 Words are temporary. Files are forever. Send me something worth keeping.",
            "🤔 Interesting text. Anyway — got any files to archive?",
            "📦 I only speak fluent <i>file</i>. Try sending a document, photo, or video.",
            "🤖 <b>Beep boop.</b> I am a bot. I do not do small talk. I do storage.",
            "📎 Nook is not a chat app. It’s a vault. Send me a file to lock away.",
            "☁️ Your message has been received, thoroughly ignored, and archived in /dev/null.",
            "📸 Nice words! Unfortunately I can’t archive those. Got a photo instead?",
            "🗃 I’m basically a very opinionated filing cabinet. Files only, please.",
            "🙅 <b>No files detected.</b> My whole purpose is crumbling before me.",
        ]
        reply = _IDLE_REPLIES[update.message.message_id % len(_IDLE_REPLIES)]
        await update.message.reply_text(reply, parse_mode="HTML")
        return

    # ── /edit caption capture ──────────────────────────────────────────────────
    if session.get("status") == "awaiting_edit_caption":
        new_caption = update.message.text.strip()
        upload_id = session.get("edit_upload_id")
        filename = session.get("edit_filename", "file")
        channel_id = session.get("edit_channel_id")
        message_id = session.get("edit_message_id")

        clear_session(user_id)

        if not upload_id:
            await update.message.reply_text("Something went wrong. Please try /edit again.")
            return

        ok = update_upload_caption(upload_id, new_caption)

        if ok:
            # Also patch the caption on the archived Telegram message
            if channel_id and message_id:
                await _apply_channel_caption_edit(
                    context.bot, channel_id, message_id, new_caption
                )
            await update.message.reply_text(
                f"✏️ Caption for <b>{html.escape(filename)}</b> updated to:\n"
                f"<i>{html.escape(new_caption)}</i>",
                parse_mode="HTML"
            )
            logger.info(
                f"Caption for upload #{upload_id} updated by user {user_id} "
                "via text prompt."
            )
        else:
            await update.message.reply_text(
                f"Could not update caption — upload #{upload_id} not found."
            )
        return

    # ── Upload caption capture ────────────────────────────────────────────────
    if session.get("status") != "awaiting_caption_text":
        return

    # Capture caption
    caption = update.message.text.strip()

    from cache.sessions import upload_sessions
    upload_sessions[user_id]["caption"] = caption
    upload_sessions[user_id]["status"] = "ready"

    channels = fetch_available_channels(user_id)

    if not channels:
        await update.message.reply_text(
            "No channels available. Register one with /addprivatechannel."
        )
        clear_session(user_id)
        return

    keyboard = build_channel_keyboard(channels)

    # Single reply: confirms caption + shows channel selection
    await update.message.reply_text(
        f'Caption set to "{caption}".\nChoose a destination channel:',
        reply_markup=keyboard
    )
