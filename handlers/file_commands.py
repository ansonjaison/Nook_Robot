"""
handlers/file_commands.py
─────────────────────────
Implements /delete and /edit as reply-based commands.

Usage:
  • Swipe-to-reply on any forwarded file message in the bot chat,
    then send /delete  → confirmation prompt → confirmed delete.
  • Swipe-to-reply on any forwarded file message in the bot chat,
    then send /edit [new caption]  → updates caption immediately,
    or (if no args) the bot asks for the caption as plain text next.

The bot chat messages that carry file content are copies forwarded
from the archive channel.  We store the source channel ID + message
ID in the DB so we can look up the upload from those coordinates.
"""

import html
import time

from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes

from core.logger import logger
from core.permissions import is_admin

from database.uploads_repo import (
    get_upload_by_id,
    get_upload_by_channel_message_id,
    get_upload_by_file_id,
    update_upload_caption,
)

from middleware.auth import require_auth
from middleware.rate_limit import rate_limit
from middleware.logging import log_update

from cache.sessions import upload_sessions
from services.session_service import set_session, get_session, clear_session


def _build_message_link(telegram_channel_id: int, telegram_message_id: int) -> str:
    """
    Build a t.me deep link to a specific message in a Telegram channel.
    Private channels use the numeric ID with the -100 prefix stripped.
    """
    # Strip the -100 supergroup prefix to get the bare numeric channel ID
    numeric_id = str(telegram_channel_id).lstrip("-").removeprefix("100")
    return f"https://t.me/c/{numeric_id}/{telegram_message_id}"


async def _apply_channel_caption_edit(
    bot,
    telegram_channel_id: int,
    telegram_message_id: int,
    new_caption: str,
):
    """
    Edit the caption of an archived message in the Telegram channel.
    Silently ignored if the message type does not support captions.
    """
    try:
        await bot.edit_message_caption(
            chat_id=telegram_channel_id,
            message_id=telegram_message_id,
            caption=new_caption,
        )
    except Exception as e:
        logger.warning(
            f"Could not update channel caption for message "
            f"{telegram_message_id} in {telegram_channel_id}: {e}"
        )


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _resolve_upload_from_reply(update: Update):
    """
    Given a message that is a reply, try to find the matching upload.

    The bot forwards files from the archive channel into the user's chat.
    Telegram stores the origin chat/message in forward_from_chat /
    forward_from_message_id on copied messages *only when* copy_message
    preserves the forward header.  Since we use copy_message without
    forward attribution, we fall back to a secondary approach:

    The info-card message sent right AFTER every forwarded file contains
    the upload ID in monospace as `#<id>`.  But the user is more likely
    to reply to the FILE message itself, not the info card.

    Strategy: look at the replied-to message.  If it carries a
    forward_from_chat (channel), use that.  Otherwise, if it has
    forward_origin, use that.  If all else fails, return None and let
    the caller guide the user to reply to the *info card* instead (which
    contains the ID).

    NOTE: Telegram's copy_message does NOT preserve forward headers by
    default, so the forwarded file message in the bot chat will NOT have
    forward_from_chat.  The safe approach is to have users reply to the
    info card (the text message with `ID: #<n>`) and parse that ID.
    """
    replied = update.message.reply_to_message
    if not replied:
        return None, None

    # Case 1: the replied message is an info card containing "ID: #<n>"
    if replied.text:
        import re
        m = re.search(r"ID:\s*`?#?(\d+)`?", replied.text)
        if m:
            upload_id = int(m.group(1))
            upload = get_upload_by_id(upload_id)
            return upload, upload_id

    # Case 2: forwarded from channel (forward header present)
    origin = getattr(replied, "forward_origin", None)
    if origin and hasattr(origin, "chat") and hasattr(origin, "message_id"):
        upload = get_upload_by_channel_message_id(
            origin.chat.id, origin.message_id
        )
        if upload:
            return upload, upload["id"]

    # Case 3: replied message is a media file — extract file_id and match DB
    # copy_message strips forward headers so Cases 1/2 may fail for media replies.
    file_id = None
    if replied.document:
        file_id = replied.document.file_id
    elif replied.photo:
        file_id = replied.photo[-1].file_id  # largest size
    elif replied.video:
        file_id = replied.video.file_id
    elif replied.audio:
        file_id = replied.audio.file_id
    elif replied.voice:
        file_id = replied.voice.file_id

    if file_id:
        upload = get_upload_by_file_id(file_id)
        if upload:
            return upload, upload["id"]

    return None, None


def _ownership_check(upload, user_id: int) -> bool:
    return upload["user_id"] == user_id or is_admin(user_id)


# ─── /delete command ──────────────────────────────────────────────────────────

@require_auth
@rate_limit
@log_update
async def delete_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    /delete — Must be sent as a reply to a file's info card.
    Sends a confirmation prompt (Yes / No inline buttons).
    The filename in the prompt is a clickable link to the archived message.
    """
    user_id = update.effective_user.id

    upload, upload_id = _resolve_upload_from_reply(update)

    if not upload:
        await update.message.reply_text(
            "↩️ <b>How to delete a file:</b>\n\n"
            "1. Find the file using /find or /recent\n"
            "2. Swipe-to-reply on the <b>info card</b> (the text message "
            "showing the filename and ID)\n"
            "3. Send /delete",
            parse_mode="HTML"
        )
        return

    if not _ownership_check(upload, user_id):
        await update.message.reply_text(
            "⛔ You can only delete your own files."
        )
        return

    filename = upload["filename"] or f"{upload['file_type']} file"

    # Build a clickable link to the archived message in the channel
    msg_link = _build_message_link(
        upload["telegram_channel_id"],
        upload["telegram_message_id"],
    )
    filename_linked = f'<a href="{msg_link}">{html.escape(filename)}</a>'

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "✅ Yes, delete",
                callback_data=f"confirm_delete:{upload_id}"
            ),
            InlineKeyboardButton(
                "❌ Cancel",
                callback_data="confirm_delete:cancel"
            ),
        ]
    ])

    await update.message.reply_text(
        f"🗑 Delete {filename_linked} (ID #{upload_id})?\n"
        "<b>This cannot be undone.</b>",
        parse_mode="HTML",
        reply_markup=keyboard
    )


# ─── /edit command ────────────────────────────────────────────────────────────

@require_auth
@rate_limit
@log_update
async def edit_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    /edit [new caption] — Must be sent as a reply to a file's info card.
    If a caption is provided inline, updates the DB and the Telegram channel
    message immediately.  Otherwise prompts for the caption as plain text.
    """
    user_id = update.effective_user.id

    upload, upload_id = _resolve_upload_from_reply(update)

    if not upload:
        await update.message.reply_text(
            "↩️ <b>How to edit a file's caption:</b>\n\n"
            "1. Find the file using /find or /recent\n"
            "2. Swipe-to-reply on the <b>info card</b> (the text message "
            "showing the filename and ID)\n"
            "3. Send <code>/edit Your new caption here</code>\n"
            "   or just <code>/edit</code> and the bot will ask for it",
            parse_mode="HTML"
        )
        return

    if not _ownership_check(upload, user_id):
        await update.message.reply_text(
            "⛔ You can only edit your own files."
        )
        return

    filename = upload["filename"] or f"{upload['file_type']} file"
    inline_caption = " ".join(context.args).strip() if context.args else ""

    if inline_caption:
        # Update DB
        update_upload_caption(upload_id, inline_caption)
        # Update the actual message caption in the Telegram archive channel
        await _apply_channel_caption_edit(
            context.bot,
            upload["telegram_channel_id"],
            upload["telegram_message_id"],
            inline_caption,
        )
        await update.message.reply_text(
            f"✏️ Caption for <b>{html.escape(filename)}</b> updated to:\n"
            f"<i>{html.escape(inline_caption)}</i>",
            parse_mode="HTML"
        )
        logger.info(
            f"Caption for upload #{upload_id} updated by user {user_id}."
        )
    else:
        # Store session so handle_text_input knows what to do next.
        # Also persist channel coordinates so text_input can patch the channel.
        upload_sessions[user_id] = {
            "status": "awaiting_edit_caption",
            "edit_upload_id": upload_id,
            "edit_filename": filename,
            "edit_channel_id": upload["telegram_channel_id"],
            "edit_message_id": upload["telegram_message_id"],
            "_created_at": time.time(),
        }
        await update.message.reply_text(
            f"✏️ Send the new caption for <b>{html.escape(filename)}</b>:\n"
            "(or /cancel to abort)",
            parse_mode="HTML"
        )
