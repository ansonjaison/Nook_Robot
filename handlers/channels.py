from telegram import Update
from telegram.ext import ContextTypes

from services.channel_service import (
    add_private_channel,
    fetch_available_channels
)

from core.validators import is_valid_channel_id

from middleware.auth import require_auth
from middleware.rate_limit import rate_limit
from middleware.logging import log_update


@require_auth
@rate_limit
@log_update
async def add_private_channel_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if len(context.args) < 2:
        await update.message.reply_text(
            "Usage:\n/addprivatechannel <name> <channel_id>\n\n"
            "Steps:\n"
            "1. Create a Telegram channel\n"
            "2. Add Nook bot as admin in that channel\n"
            "3. Run this command with the channel ID (starts with -100)"
        )
        return

    name = context.args[0]
    channel_id_str = context.args[1]

    if not is_valid_channel_id(channel_id_str):
        await update.message.reply_text(
            "Invalid channel ID.\n"
            "Channel IDs start with -100 (e.g. -1001234567890)."
        )
        return

    channel_id = int(channel_id_str)

    # Verify the bot is actually admin in the channel
    try:
        bot_member = await context.bot.get_chat_member(
            chat_id=channel_id,
            user_id=context.bot.id
        )
        if bot_member.status not in ("administrator", "creator"):
            await update.message.reply_text(
                "Nook bot is not an admin in that channel.\n"
                "Please add the bot as an admin and try again."
            )
            return
    except Exception:
        await update.message.reply_text(
            "Could not access that channel.\n"
            "Make sure:\n"
            "1. The channel ID is correct\n"
            "2. Nook bot is added as admin in the channel"
        )
        return

    success, error = add_private_channel(
        name=name,
        telegram_channel_id=channel_id,
        owner_user_id=update.effective_user.id
    )

    if not success:
        if error == "already_registered":
            await update.message.reply_text(
                f"This channel is already registered in Nook."
            )
        else:
            await update.message.reply_text("Failed to register channel.")
        return

    # Send a config-success message to the channel itself to confirm connectivity
    try:
        await context.bot.send_message(
            chat_id=channel_id,
            text=(
                f"✅ <b>Nook is connected to this channel.</b>\n\n"
                f"Channel name: <b>{name}</b>\n"
                "Files archived via Nook will be stored here.\n\n"
                "<i>This is an automated configuration message.</i>"
            ),
            parse_mode="HTML"
        )
    except Exception as e:
        # Registration already succeeded — warn but don’t fail
        await update.message.reply_text(
            f"⚠️ Channel registered, but could not send a confirmation message "
            f"to the channel: {e}\n"
            "Make sure the bot has permission to post messages."
        )
        return

    await update.message.reply_text(
        f"Private channel *{name}* registered successfully.",
        parse_mode="Markdown"
    )


@require_auth
@rate_limit
@log_update
async def channels_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    channels = fetch_available_channels(update.effective_user.id)

    if not channels:
        await update.message.reply_text(
            "No channels available.\n"
            "Register a private channel with /addprivatechannel "
            "or ask an admin to add a shared channel."
        )
        return

    lines = ["*Available Channels*\n"]

    for channel in channels:
        icon = "🌍" if channel["visibility"] == "shared" else "🔒"
        lines.append(f"{icon} {channel['name']}")

    await update.message.reply_text(
        "\n".join(lines),
        parse_mode="Markdown"
    )