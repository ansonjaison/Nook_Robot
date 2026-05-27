from telegram import Update
from telegram.ext import ContextTypes

from services.search_service import search_files, get_recent
from keyboards.pagination_keyboard import build_pagination_keyboard
from core.validators import is_valid_search_query
from core.constants import UPLOAD_PAGE_SIZE
from core.result_card import send_result_info_card

from middleware.auth import require_auth
from middleware.rate_limit import rate_limit
from middleware.logging import log_update


def _parse_search_args(args):
    """
    Parse /find arguments into (query_string, filters_dict).

    Flags:
      --type    document | photo | video
      --channel <partial name>
      --from    YYYY-MM-DD
      --to      YYYY-MM-DD
      --sort    newest | oldest | largest
      --mine    (boolean flag)
      --shared  (boolean flag)
    """

    query_parts = []
    filters = {}
    i = 0

    while i < len(args):
        arg = args[i]

        if arg.startswith("--"):
            key = arg[2:]

            if key in ("mine", "shared"):
                filters[key] = True
                i += 1
            elif i + 1 < len(args) and not args[i + 1].startswith("--"):
                filters[key] = args[i + 1]
                i += 2
            else:
                i += 1
        else:
            query_parts.append(arg)
            i += 1

    return " ".join(query_parts), filters


@require_auth
@rate_limit
@log_update
async def find_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user_id = update.effective_user.id

    # No args → show recent uploads instead of a usage error
    if not context.args:
        results = get_recent(user_id, limit=5)

        if not results:
            await update.message.reply_text(
                "No uploads yet.\n\n"
                "Tip: /find <query> [--type pdf] [--channel name] "
                "[--from YYYY-MM-DD] [--to YYYY-MM-DD] "
                "[--sort newest|oldest|largest] [--mine] [--shared]"
            )
            return

        await update.message.reply_text("Showing your recent uploads:")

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
        return

    query, filters = _parse_search_args(context.args)

    if query and not is_valid_search_query(query):
        await update.message.reply_text(
            "Query too short. Please use at least 2 characters."
        )
        return

    owner_filter = None
    if filters.get("mine"):
        owner_filter = "mine"
    elif filters.get("shared"):
        owner_filter = "shared"

    results = search_files(
        user_id=user_id,
        query=query,
        page=1,
        file_type=filters.get("type"),
        channel_name=filters.get("channel"),
        date_from=filters.get("from"),
        date_to=filters.get("to"),
        sort=filters.get("sort", "newest"),
        owner_filter=owner_filter
    )

    if not results:
        await update.message.reply_text(
            "No results found for your search."
        )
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

    has_next = len(results) >= UPLOAD_PAGE_SIZE

    keyboard = build_pagination_keyboard(
        query=query,
        current_page=1,
        has_next=has_next,
        filters=filters
    )

    filter_parts = [
        f"{k}={v}" for k, v in filters.items() if v is not True
    ] + [
        f"--{k}" for k, v in filters.items() if v is True
    ]

    summary = f"Found {len(results)} result(s)"
    if filter_parts:
        summary += f"  |  {', '.join(filter_parts)}"

    await update.message.reply_text(
        summary,
        reply_markup=keyboard
    )