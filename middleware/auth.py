from functools import wraps

from core.permissions import is_allowed


def require_auth(func):
    """
    Decorator — rejects any handler call from a user
    who is not in the allowlist or admin list.
    Works for both message handlers and callback handlers.
    """

    @wraps(func)
    async def wrapper(update, context):

        user = update.effective_user

        if not user:
            return

        if not is_allowed(user.id):

            if update.message:
                await update.message.reply_text(
                    "Access denied. You are not on the Nook allowlist.\n\n"
                    "Nook is a private, self-hosted Telegram archival bot. "
                    "The live @Nook_Robot instance is admin-controlled and invite-only.\n\n"
                    "--- About Nook ---\n"
                    "Nook turns your Telegram channels into a searchable file archive. "
                    "Upload files, tag them, and retrieve anything instantly via commands.\n\n"
                    "Site: https://nookbot.vercel.app/\n"
                    "Repo: https://github.com/ansonjaison/Nook_Robot\n"
                    "Legal: https://github.com/ansonjaison/Nook_Robot/blob/main/LEGAL.md\n\n"
                    "To run your own instance, clone the repo and follow the self-host guide.\n"
                    "To request access to this instance, contact: @AnsonJaison_bot"
                )
            elif update.callback_query:
                await update.callback_query.answer(
                    "Access denied. You are not authorized to use this Nook instance.",
                    show_alert=True
                )

            return

        return await func(update, context)

    return wrapper
