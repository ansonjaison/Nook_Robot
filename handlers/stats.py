from telegram import Update
from telegram.ext import ContextTypes

from database.stats_repo import (
    get_total_uploads,
    get_total_users,
    get_total_channels,
    get_total_file_size
)

from core.permissions import is_admin

from middleware.auth import require_auth
from middleware.rate_limit import rate_limit
from middleware.logging import log_update


def _format_bytes(size: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


@require_auth
@rate_limit
@log_update
async def stats_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user_id = update.effective_user.id

    if not is_admin(user_id):
        await update.message.reply_text("Admin only.")
        return

    total_uploads = get_total_uploads()
    total_users = get_total_users()
    total_channels = get_total_channels()
    total_size = get_total_file_size()

    await update.message.reply_text(
        "📊 *Nook Statistics*\n\n"
        f"📤 Uploads: `{total_uploads}`\n"
        f"👥 Users: `{total_users}`\n"
        f"📁 Channels: `{total_channels}`\n"
        f"💾 Total size: `{_format_bytes(total_size)}`",
        parse_mode="Markdown"
    )