from telegram import Update
from telegram.ext import ContextTypes

from database.tags_repo import add_tag, search_by_tag
from core.result_card import send_result_info_card

from middleware.auth import require_auth
from middleware.rate_limit import rate_limit
from middleware.logging import log_update


@require_auth
@rate_limit
@log_update
async def tag_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    /tag <upload_id> #tag1 #tag2 ...
    Manually attach tags to a stored upload.
    Tags shown in info cards under each search result.
    """

    if len(context.args) < 2:
        await update.message.reply_text(
            "Usage: /tag <upload_id> #tag1 #tag2 ...\n\n"
            "The upload ID is shown in the info card beneath each search result."
        )
        return

    try:
        upload_id = int(context.args[0].lstrip("#"))
    except ValueError:
        await update.message.reply_text(
            "Invalid upload ID. Use the numeric ID from the info card (e.g. #42)."
        )
        return

    raw_tags = context.args[1:]
    tags = [
        t.lower() if t.startswith("#") else f"#{t.lower()}"
        for t in raw_tags
        if len(t) > 1
    ]

    if not tags:
        await update.message.reply_text(
            "No valid tags provided. Tags must start with # "
            "(e.g. /tag 42 #passport #travel)."
        )
        return

    for tag in tags:
        add_tag(upload_id, tag)

    await update.message.reply_text(
        f"Added {len(tags)} tag(s) to upload #{upload_id}: "
        + " ".join(tags)
    )


@require_auth
@rate_limit
@log_update
async def findtag_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """
    /findtag #tag
    Retrieve all uploads tagged with a given hashtag.
    """

    if not context.args:
        await update.message.reply_text("Usage: /findtag #tag")
        return

    tag = context.args[0]
    if not tag.startswith("#"):
        tag = "#" + tag

    user_id = update.effective_user.id

    results = search_by_tag(user_id, tag)

    if not results:
        await update.message.reply_text(
            f"No files found with tag {tag}."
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

    await update.message.reply_text(
        f"Found {len(results)} file(s) tagged {tag}."
    )
