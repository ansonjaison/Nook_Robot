"""
callbacks/confirm_callbacks.py
──────────────────────────────
Handles the inline keyboard confirmations spawned by /delete.

Callback data patterns:
  confirm_delete:<upload_id>   — confirmed delete
  confirm_delete:cancel        — user backed out
"""

from core.logger import logger
from core.permissions import is_admin

from database.uploads_repo import (
    get_upload_by_id,
    delete_upload,
)


async def handle_confirm_delete_callback(update, context):
    """
    Fires when the user taps ✅ Yes or ❌ Cancel on the /delete prompt.
    """
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data  # e.g. "confirm_delete:42" or "confirm_delete:cancel"

    parts = data.split(":", 1)
    payload = parts[1] if len(parts) > 1 else ""

    # ── Cancel ──────────────────────────────────────────────────────────────
    if payload == "cancel":
        try:
            await query.message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass
        await query.message.reply_text("Deletion cancelled.")
        return

    # ── Confirm ─────────────────────────────────────────────────────────────
    try:
        upload_id = int(payload)
    except ValueError:
        await query.message.reply_text("Invalid confirmation request.")
        return

    upload = get_upload_by_id(upload_id)

    if not upload:
        try:
            await query.message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass
        await query.message.reply_text(
            "This file has already been deleted."
        )
        return

    # Ownership re-check (guard against forwarded confirmation messages)
    is_owner = upload["user_id"] == user_id
    if not is_owner and not is_admin(user_id):
        await query.answer(
            "You can only delete your own uploads.",
            show_alert=True
        )
        return

    archive_channel_id = upload["telegram_channel_id"]
    archive_message_id = upload["telegram_message_id"]
    filename = upload["filename"] or f"{upload['file_type']} file"

    # Delete from DB
    delete_upload(upload_id)

    # Attempt to delete from archive channel (silent fail)
    try:
        await context.bot.delete_message(
            chat_id=archive_channel_id,
            message_id=archive_message_id
        )
    except Exception:
        pass

    # Remove the confirmation buttons
    try:
        await query.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

    await query.message.reply_text(
        f"🗑 *{filename}* deleted from Nook.",
        parse_mode="Markdown"
    )

    logger.info(f"Upload #{upload_id} deleted by user {user_id}.")
