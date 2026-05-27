from telegram import Update
from telegram.ext import ContextTypes

from core.permissions import is_admin
from services.user_service import ensure_user_exists
from services.search_service import get_recent
from core.result_card import send_result_info_card

from middleware.auth import require_auth
from middleware.rate_limit import rate_limit
from middleware.logging import log_update


@require_auth
@rate_limit
@log_update
async def start_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    ensure_user_exists(user)

    name = user.first_name or "there"

    await update.message.reply_text(
        f"Welcome to Nook, {name}.\n\n"
        "Nook is your personal archival vault inside Telegram.\n\n"
        "Send any file, photo, or video to archive it.\n"
        "Use /find to search your files.\n"
        "Use /help to see all commands."
    )


@require_auth
@rate_limit
@log_update
async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user

    user_commands = (
        "*User Commands*\n"
        "/find `<query>` — Search files (no args shows recent)\n"
        "  `--type pdf|photo|video`\n"
        "  `--channel <name>`\n"
        "  `--from YYYY-MM-DD  --to YYYY-MM-DD`\n"
        "  `--sort newest|oldest|largest`\n"
        "  `--mine`  or  `--shared`\n"
        "/recent `[N]` — Recent uploads (default 5, max 20)\n"
        "/channels — List your channels\n"
        "/addprivatechannel `<name> <channel_id>`\n"
        "/findtag `#tag` — Search by hashtag\n"
        "/tag `<upload_id> #tag1 #tag2` — Tag an upload\n"
        "/delete — ↩️ Reply to a file's info card, then send /delete\n"
        "/edit `[caption]` — ↩️ Reply to a file's info card, then send\n"
        "  `/edit New caption` (or just `/edit` to be prompted)\n"
        "/help — This message"
    )

    admin_commands = (
        "\n\n*Admin Commands*\n"
        "/addsharedchannel `<name> <channel_id>`\n"
        "/adduser `<user_id> [username]`\n"
        "/removeuser `<user_id>`\n"
        "/users — List all users\n"
        "/stats — Platform statistics"
    )

    text = user_commands
    if is_admin(user.id):
        text += admin_commands
    text += "\n\n/about - About Nook & contact"

    await update.message.reply_text(text, parse_mode="Markdown")


@require_auth
@rate_limit
@log_update
async def about_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    /about  — Project info, links, disclaimers, and contact.
    """
    text = (
        "Nook - Telegram-Native Archival & Retrieval Vault\n\n"
        "Nook is a self-hosted, open-source Telegram bot that turns your "
        "channels into a searchable, permission-aware file archive. "
        "Upload any file, tag it, and retrieve it instantly via commands — "
        "without leaving Telegram.\n\n"
        "Links\n"
        "🌐 Site: https://nookbot.vercel.app/\n"
        "Repo: https://github.com/ansonjaison/Nook_Robot\n"
        "Contact: @AnsonJaison_bot\n\n"
        "Disclaimers\n"
        "- Nook stores file_id references, not actual files. "
        "Telegram may expire these without notice. Do not rely on Nook as a sole backup.\n"
        "- Only archive files you own or have permission to copy.\n"
        "- Keep your instance private. Do not open it to strangers.\n"
        "- The authors accept no liability for data loss, bot suspension, "
        "or Telegram account actions.\n\n"
        "Full legal notice: https://github.com/ansonjaison/Nook_Robot/blob/main/LEGAL.md\n"
        "MIT License - built by Anson Mathew Jaison"
    )
    await update.message.reply_text(text, disable_web_page_preview=True)


@require_auth
@rate_limit
@log_update
async def recent_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    /recent [N]  — show N most recent uploads (1–20, default 5).
    """
    user_id = update.effective_user.id

    # Parse optional count argument
    limit = 5
    if context.args:
        try:
            limit = max(1, min(20, int(context.args[0])))
        except ValueError:
            await update.message.reply_text(
                "Usage: /recent [N]  (N is a number between 1 and 20)"
            )
            return

    results = get_recent(user_id, limit=limit)

    if not results:
        await update.message.reply_text("No recent uploads found.")
        return

    for result in results:
        await context.bot.copy_message(
            chat_id=update.effective_chat.id,
            from_chat_id=result["telegram_channel_id"],
            message_id=result["telegram_message_id"]
        )
        await send_result_info_card(
            context=context,
            chat_id=update.effective_chat.id,
            result=result
        )