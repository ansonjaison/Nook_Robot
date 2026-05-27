import io
import os
import sqlite3
import tempfile

from telegram import Update
from telegram.ext import ContextTypes

from core.permissions import is_admin
from services.channel_service import add_shared_channel
from database.users_repo import (
    create_user,
    remove_user,
    get_all_users
)

from middleware.auth import require_auth
from middleware.rate_limit import rate_limit
from middleware.logging import log_update


@require_auth
@rate_limit
@log_update
async def add_shared_channel_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user_id = update.effective_user.id

    if not is_admin(user_id):
        await update.message.reply_text("Admin only.")
        return

    if len(context.args) < 2:
        await update.message.reply_text(
            "Usage:\n/addsharedchannel <name> <channel_id>"
        )
        return

    name = context.args[0]
    channel_id = int(context.args[1])

    # Verify bot admin status in the channel
    try:
        bot_member = await context.bot.get_chat_member(
            chat_id=channel_id,
            user_id=context.bot.id
        )
        if bot_member.status not in ("administrator", "creator"):
            await update.message.reply_text(
                "Nook bot is not an admin in that channel. "
                "Please add the bot as admin first."
            )
            return
    except Exception:
        await update.message.reply_text(
            "Could not verify bot access to that channel. "
            "Check the channel ID and bot admin status."
        )
        return

    success, error = add_shared_channel(
        name=name,
        telegram_channel_id=channel_id
    )

    if not success:
        if error == "already_registered":
            await update.message.reply_text(
                "This channel is already registered in Nook."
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
                "Files archived via Nook will be stored here "
                "(shared channel — accessible to all users).\n\n"
                "<i>This is an automated configuration message.</i>"
            ),
            parse_mode="HTML"
        )
    except Exception as e:
        await update.message.reply_text(
            f"⚠️ Channel registered, but could not send a confirmation message "
            f"to the channel: {e}\n"
            "Make sure the bot has permission to post messages."
        )
        return

    await update.message.reply_text(
        f"Shared channel *{name}* added.",
        parse_mode="Markdown"
    )


@require_auth
@rate_limit
@log_update
async def add_user_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user_id = update.effective_user.id

    if not is_admin(user_id):
        await update.message.reply_text("Admin only.")
        return

    if len(context.args) < 1:
        await update.message.reply_text(
            "Usage:\n/adduser <user_id> [username]"
        )
        return

    new_user_id = int(context.args[0])
    username = context.args[1] if len(context.args) > 1 else None

    create_user(
        telegram_user_id=new_user_id,
        username=username,
        role="user"
    )

    await update.message.reply_text(
        f"User `{new_user_id}`"
        + (f" (@{username})" if username else "")
        + " added.",
        parse_mode="Markdown"
    )


@require_auth
@rate_limit
@log_update
async def remove_user_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user_id = update.effective_user.id

    if not is_admin(user_id):
        await update.message.reply_text("Admin only.")
        return

    if len(context.args) < 1:
        await update.message.reply_text(
            "Usage:\n/removeuser <user_id>"
        )
        return

    target_user_id = int(context.args[0])
    remove_user(target_user_id)

    await update.message.reply_text(
        f"User `{target_user_id}` removed.",
        parse_mode="Markdown"
    )


@require_auth
@rate_limit
@log_update
async def users_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user_id = update.effective_user.id

    if not is_admin(user_id):
        await update.message.reply_text("Admin only.")
        return

    users = get_all_users()

    if not users:
        await update.message.reply_text("No users found.")
        return

    lines = ["*Users*\n"]

    for user in users:
        username_part = (
            f"@{user['username']}"
            if user["username"]
            else "no username"
        )
        lines.append(
            f"`{user['telegram_user_id']}` "
            f"({username_part}) — {user['role']}"
        )

    await update.message.reply_text(
        "\n".join(lines),
        parse_mode="Markdown"
    )


@require_auth
@rate_limit
@log_update
async def export_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user_id = update.effective_user.id

    if not is_admin(user_id):
        await update.message.reply_text("Admin only.")
        return

    db_path = "storage.db"

    if not os.path.exists(db_path):
        await update.message.reply_text(
            "⚠️ storage.db not found on this server."
        )
        return

    await update.message.reply_text("⏳ Preparing database export…")

    # Use the SQLite backup API for a clean, consistent snapshot.
    # Reading the raw file on a live WAL-mode database can produce a corrupt copy.
    from database.connection import conn as live_conn

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            tmp_path = tmp.name

        dest_conn = sqlite3.connect(tmp_path)
        live_conn.backup(dest_conn)
        dest_conn.close()

        with open(tmp_path, "rb") as f:
            await context.bot.send_document(
                chat_id=update.effective_chat.id,
                document=f,
                filename="storage.db",
                caption=(
                    "📦 <b>Nook Database Export</b>\n\n"
                    "Place this file in the root directory of your new server "
                    "alongside your <code>.env</code> to migrate seamlessly.\n"
                    "No schema changes needed — just restart the bot."
                ),
                parse_mode="HTML"
            )
    except Exception as e:
        await update.message.reply_text(
            f"❌ Export failed: {e}"
        )
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)