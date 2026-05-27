import asyncio

from telegram import Update
from telegram.ext import ContextTypes

from core.logger import logger

from services.channel_service import fetch_available_channels
from services.media_group_service import (
    add_media_group_item,
    get_media_group_items,
)
from services.user_service import ensure_user_exists
from services.session_service import set_session, get_session

from keyboards.channel_keyboard import build_channel_keyboard
from keyboards.caption_keyboard import build_caption_prompt_keyboard

from middleware.auth import require_auth
from middleware.rate_limit import rate_limit
from middleware.logging import log_update


# Tracks media_group_ids that already have a pending asyncio task.
# Prevents scheduling duplicate processing tasks for the same album.
_scheduled_media_groups: set = set()


# ─── Shared helpers ──────────────────────────────────────────────────────────

async def _prompt_caption_or_channel(message, user_id: int):
    """
    If the session has no caption, show the caption prompt keyboard.
    Otherwise go straight to channel selection.
    """
    session = get_session(user_id)
    if not session:
        return

    if not session.get("caption"):
        from cache.sessions import upload_sessions
        upload_sessions[user_id]["status"] = "awaiting_caption_decision"
        await message.reply_text(
            "No caption provided. Would you like to add one?",
            reply_markup=build_caption_prompt_keyboard()
        )
    else:
        await _prompt_channel_selection_msg(message, user_id)


async def _prompt_channel_selection_msg(message, user_id: int):
    """Send the channel selection keyboard via a message object."""
    channels = fetch_available_channels(user_id)

    if not channels:
        await message.reply_text(
            "No channels available.\n"
            "Ask an admin to add a shared channel, "
            "or register a private one with /addprivatechannel."
        )
        return

    await message.reply_text(
        "Choose a destination channel:",
        reply_markup=build_channel_keyboard(channels)
    )


# ─── File handlers ────────────────────────────────────────────────────────────

@require_auth
@rate_limit
@log_update
async def handle_document(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    ensure_user_exists(user)

    if get_session(user.id):
        await update.message.reply_text(
            "Previous pending upload replaced with this file."
        )

    document = update.message.document
    set_session(user.id, {
        "mode": "single",
        "file_type": "document",
        "file": document,
        "caption": update.message.caption or "",
        "message_id": update.message.message_id,
        "chat_id": update.effective_chat.id,
        "status": "ready",
    })

    await _prompt_caption_or_channel(update.message, user.id)


@require_auth
@rate_limit
@log_update
async def handle_photo(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    ensure_user_exists(user)

    photo = update.message.photo[-1]  # largest resolution
    caption = update.message.caption or ""
    media_group_id = update.message.media_group_id

    if media_group_id:
        add_media_group_item(media_group_id, {
            "file_type": "photo",
            "file": photo,
            "caption": caption,
            "chat_id": update.effective_chat.id,
            "message_id": update.message.message_id,
            "user_id": user.id,
            "media_group_id": media_group_id,
        })

        # Schedule one processing task per album, no job queue needed
        if media_group_id not in _scheduled_media_groups:
            _scheduled_media_groups.add(media_group_id)
            asyncio.create_task(
                _process_media_group_after_delay(
                    media_group_id=media_group_id,
                    user_id=user.id,
                    chat_id=update.effective_chat.id,
                    bot=context.bot,
                )
            )
        return

    # Single photo
    if get_session(user.id):
        await update.message.reply_text(
            "Previous pending upload replaced with this photo."
        )

    set_session(user.id, {
        "mode": "single",
        "file_type": "photo",
        "file": photo,
        "caption": caption,
        "message_id": update.message.message_id,
        "chat_id": update.effective_chat.id,
        "status": "ready",
    })

    await _prompt_caption_or_channel(update.message, user.id)


@require_auth
@rate_limit
@log_update
async def handle_video(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    ensure_user_exists(user)

    video = update.message.video
    caption = update.message.caption or ""
    media_group_id = update.message.media_group_id

    if media_group_id:
        add_media_group_item(media_group_id, {
            "file_type": "video",
            "file": video,
            "caption": caption,
            "chat_id": update.effective_chat.id,
            "message_id": update.message.message_id,
            "user_id": user.id,
            "media_group_id": media_group_id,
        })

        if media_group_id not in _scheduled_media_groups:
            _scheduled_media_groups.add(media_group_id)
            asyncio.create_task(
                _process_media_group_after_delay(
                    media_group_id=media_group_id,
                    user_id=user.id,
                    chat_id=update.effective_chat.id,
                    bot=context.bot,
                )
            )
        return

    if get_session(user.id):
        await update.message.reply_text(
            "Previous pending upload replaced with this video."
        )

    set_session(user.id, {
        "mode": "single",
        "file_type": "video",
        "file": video,
        "caption": caption,
        "message_id": update.message.message_id,
        "chat_id": update.effective_chat.id,
        "status": "ready",
    })

    await _prompt_caption_or_channel(update.message, user.id)


# ─── Media group async task ───────────────────────────────────────────────────

async def _process_media_group_after_delay(
    media_group_id: str,
    user_id: int,
    chat_id: int,
    bot,
    delay: float = 2.0
):
    """
    Waits `delay` seconds for remaining album items to arrive,
    then stores the session and prompts for caption / channel.

    Runs as a plain asyncio task — no APScheduler / job queue needed.
    """

    await asyncio.sleep(delay)

    # Clean up the scheduled-set so the same group can re-run if needed
    _scheduled_media_groups.discard(media_group_id)

    items = get_media_group_items(media_group_id)

    if not items:
        logger.warning(
            f"Media group {media_group_id} had no items after delay."
        )
        return

    # Use the first non-empty caption as the album's common caption
    common_caption = next(
        (item["caption"] for item in items if item.get("caption")),
        ""
    )

    set_session(user_id, {
        "mode": "media_group",
        "media_group_id": media_group_id,
        "items": items,
        "caption": common_caption,
        "chat_id": chat_id,
        "status": "ready",
    })

    item_count = len(items)

    channels = fetch_available_channels(user_id)

    if not channels:
        await bot.send_message(
            chat_id=chat_id,
            text="No channels available for this album."
        )
        return

    if not common_caption:
        # No caption in album — offer to add one
        from cache.sessions import upload_sessions
        upload_sessions[user_id]["status"] = "awaiting_caption_decision"

        await bot.send_message(
            chat_id=chat_id,
            text=(
                f"Album of {item_count} file(s) received.\n"
                "Would you like to add a caption for the whole album?"
            ),
            reply_markup=build_caption_prompt_keyboard()
        )
    else:
        # Caption already present — go straight to channel selection
        await bot.send_message(
            chat_id=chat_id,
            text=f"Album of {item_count} file(s) received. Choose a channel:",
            reply_markup=build_channel_keyboard(channels)
        )

    logger.info(
        f"Media group {media_group_id} ready: "
        f"{item_count} item(s) for user {user_id}"
    )