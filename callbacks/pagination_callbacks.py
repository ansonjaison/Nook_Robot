import json

from services.search_service import search_files
from keyboards.pagination_keyboard import build_pagination_keyboard


async def handle_pagination_callback(update, context):

    query = update.callback_query
    await query.answer()

    data = query.data

    # Format: page:<page>:<payload_json>
    # maxsplit=2 — page is always at [1], rest is JSON
    parts = data.split(":", 2)

    page = int(parts[1]) if len(parts) > 1 else 1
    payload_json = parts[2] if len(parts) > 2 else "{}"

    try:
        payload = json.loads(payload_json)
    except (json.JSONDecodeError, ValueError):
        payload = {}

    search_query = payload.get("q", "")
    filters = payload.get("f", {})

    user_id = query.from_user.id

    owner_filter = None
    if filters.get("mine"):
        owner_filter = "mine"
    elif filters.get("shared"):
        owner_filter = "shared"

    results = search_files(
        user_id=user_id,
        query=search_query,
        page=page,
        file_type=filters.get("type"),
        channel_name=filters.get("channel"),
        date_from=filters.get("from"),
        date_to=filters.get("to"),
        sort=filters.get("sort", "newest"),
        owner_filter=owner_filter
    )

    if not results:
        await query.message.reply_text("No more results.")
        return

    from core.helpers import send_result_info_card

    for result in results:
        await context.bot.copy_message(
            chat_id=query.message.chat_id,
            from_chat_id=result["telegram_channel_id"],
            message_id=result["telegram_message_id"]
        )
        await send_result_info_card(
            context=context,
            chat_id=query.message.chat_id,
            result=result
        )

    keyboard = build_pagination_keyboard(
        query=search_query,
        current_page=page,
        has_next=(len(results) >= 5),
        filters=filters
    )

    await query.message.reply_text(
        f"Page {page}",
        reply_markup=keyboard
    )