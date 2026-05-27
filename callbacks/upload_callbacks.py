from cache.sessions import upload_sessions
from core.logger import logger

from services.channel_service import fetch_channel
from services.session_service import get_session, clear_session
from services.upload_service import (
    process_document_upload,
    process_photo_upload,
    process_video_upload,
    process_media_group_upload
)
from services.media_group_service import clear_media_group
from keyboards.channel_keyboard import build_channel_keyboard
from services.channel_service import fetch_available_channels


async def _send_channel_keyboard(bot, chat_id, user_id):
    """Fetch visible channels and send the channel selection keyboard."""
    channels = fetch_available_channels(user_id)

    if not channels:
        await bot.send_message(
            chat_id=chat_id,
            text=(
                "No channels available.\n"
                "Register a private channel with /addprivatechannel."
            )
        )
        return False

    keyboard = build_channel_keyboard(channels)
    await bot.send_message(
        chat_id=chat_id,
        text="📁 Choose a destination channel:",
        reply_markup=keyboard
    )
    return True


# ─── Caption callbacks ──────────────────────────────────────────────────────

async def handle_caption_callback(update, context):
    """
    Handles caption:add and caption:skip buttons.
    Both operate on the user's pending upload session.
    """

    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    action = query.data.split(":")[1]  # "add" or "skip"

    session = get_session(user_id)

    if not session:
        await query.message.reply_text(
            "Session expired. Please re-send your file."
        )
        return

    if action == "add":
        # Mark session as waiting for the user to type a caption
        upload_sessions[user_id]["status"] = "awaiting_caption_text"
        await query.message.reply_text(
            "Please type your caption and send it as a message:"
        )

    elif action == "skip":
        # Proceed directly to channel selection
        upload_sessions[user_id]["status"] = "ready"
        await _send_channel_keyboard(
            context.bot,
            query.message.chat_id,
            user_id
        )


# ─── Upload channel selection callback ─────────────────────────────────────

async def handle_upload_channel_callback(update, context):
    """
    Fires when the user taps a channel button after channel selection.
    Handles both single-file and media-group (album) sessions.
    """

    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    session = get_session(user_id)

    if not session:
        await query.message.reply_text(
            "Upload session expired. Please re-send your file."
        )
        return

    # Guard: don't allow channel selection if still awaiting caption
    if session.get("status") in ("awaiting_caption_decision", "awaiting_caption_text"):
        await query.answer(
            "Please finish the caption step first.",
            show_alert=True
        )
        return

    callback_data = query.data
    channel_id = int(callback_data.split(":")[1])

    channel = fetch_channel(channel_id)

    if not channel:
        await query.message.reply_text("Invalid channel. Please try again.")
        return

    try:
        mode = session.get("mode", "single")

        if mode == "media_group":
            items = session["items"]
            media_group_id = session["media_group_id"]
            # The common caption was set either by the user in the
            # caption prompt or auto-extracted from the album items.
            common_caption = session.get("caption", "")

            upload_ids = await process_media_group_upload(
                bot=context.bot,
                items=items,
                target_channel=channel,
                common_caption=common_caption
            )

            clear_media_group(media_group_id)

            await query.message.reply_text(
                f"Album of {len(upload_ids)} file(s) saved to "
                f"*{channel['name']}*.",
                parse_mode="Markdown"
            )

        else:
            file_type = session.get("file_type", "document")
            file_obj = session["file"]
            caption = session.get("caption", "")
            source_chat_id = session["chat_id"]
            source_message_id = session["message_id"]

            if file_type == "photo":
                await process_photo_upload(
                    bot=context.bot,
                    photo=file_obj,
                    caption=caption,
                    user_id=user_id,
                    target_channel=channel,
                    source_chat_id=source_chat_id,
                    source_message_id=source_message_id
                )
            elif file_type == "video":
                await process_video_upload(
                    bot=context.bot,
                    video=file_obj,
                    caption=caption,
                    user_id=user_id,
                    target_channel=channel,
                    source_chat_id=source_chat_id,
                    source_message_id=source_message_id
                )
            else:
                await process_document_upload(
                    bot=context.bot,
                    document=file_obj,
                    caption=caption,
                    user_id=user_id,
                    target_channel=channel,
                    source_chat_id=source_chat_id,
                    source_message_id=source_message_id
                )

            await query.message.reply_text(
                f"Saved to *{channel['name']}*.",
                parse_mode="Markdown"
            )

        logger.info(
            f"Upload completed for user {user_id} "
            f"to channel {channel['name']}"
        )

        clear_session(user_id)

    except Exception as e:
        logger.error(f"Upload error for user {user_id}: {e}")
        await query.message.reply_text(
            "Upload failed. Please try again."
        )