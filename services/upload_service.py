from database.uploads_repo import (
    create_upload,
    add_upload_file
)

from database.tags_repo import (
    extract_tags_from_caption,
    create_tags
)

from core.logger import logger


async def process_single_upload(
    bot,
    file_type,
    file_obj,
    filename,
    mime_type,
    file_size,
    caption,
    user_id,
    target_channel,
    source_chat_id,
    source_message_id
):
    """
    Copy a single file to the target channel and persist metadata.

    The `caption` parameter is passed to copy_message so that any
    caption the user typed in the second-prompt flow appears in the
    archive channel — not just in the database.

    Passing caption=None leaves the original message caption intact.
    Passing caption="" removes it.  Passing a non-empty string sets it.
    """

    sent_message = await bot.copy_message(
        chat_id=target_channel["telegram_channel_id"],
        from_chat_id=source_chat_id,
        message_id=source_message_id,
        # Override/add caption in the archive channel.
        # None means "keep the original" — used when user skips.
        caption=caption if caption else None
    )

    upload_id = create_upload(
        user_id=user_id,
        channel_id=target_channel["id"],
        caption=caption,
        file_type=file_type,
        telegram_message_id=sent_message.message_id
    )

    add_upload_file(
        upload_id=upload_id,
        filename=filename,
        telegram_file_id=file_obj.file_id,
        mime_type=mime_type,
        file_size=file_size
    )

    tags = extract_tags_from_caption(caption)
    if tags:
        create_tags(upload_id, tags)

    logger.info(
        f"{file_type} uploaded by {user_id} "
        f"to channel {target_channel['name']}"
    )

    return upload_id


async def process_document_upload(
    bot, document, caption, user_id,
    target_channel, source_chat_id, source_message_id
):
    return await process_single_upload(
        bot=bot,
        file_type="document",
        file_obj=document,
        filename=document.file_name or "untitled",
        mime_type=document.mime_type or "application/octet-stream",
        file_size=document.file_size or 0,
        caption=caption,
        user_id=user_id,
        target_channel=target_channel,
        source_chat_id=source_chat_id,
        source_message_id=source_message_id
    )


async def process_photo_upload(
    bot, photo, caption, user_id,
    target_channel, source_chat_id, source_message_id
):
    return await process_single_upload(
        bot=bot,
        file_type="photo",
        file_obj=photo,
        filename=f"photo_{photo.file_unique_id}.jpg",
        mime_type="image/jpeg",
        file_size=photo.file_size or 0,
        caption=caption,
        user_id=user_id,
        target_channel=target_channel,
        source_chat_id=source_chat_id,
        source_message_id=source_message_id
    )


async def process_video_upload(
    bot, video, caption, user_id,
    target_channel, source_chat_id, source_message_id
):
    return await process_single_upload(
        bot=bot,
        file_type="video",
        file_obj=video,
        filename=video.file_name or f"video_{video.file_unique_id}.mp4",
        mime_type=video.mime_type or "video/mp4",
        file_size=video.file_size or 0,
        caption=caption,
        user_id=user_id,
        target_channel=target_channel,
        source_chat_id=source_chat_id,
        source_message_id=source_message_id
    )


async def process_media_group_upload(
    bot,
    items,
    target_channel,
    common_caption=""
):
    """
    Process a collected media group (album).

    `common_caption` is the single shared caption for the whole album
    — either extracted from the first captioned item, or typed by the
    user in the caption prompt.  It is applied to every item so:
      1. Each photo/video in the archive channel shows the caption.
      2. The DB stores it on every upload row, making all items
         discoverable via /find and /findtag searches.
    """

    if not items:
        return []

    media_group_id = items[0].get("media_group_id")
    upload_ids = []

    for item in items:

        file_type = item["file_type"]
        file_obj = item["file"]
        # Use common_caption if provided; fall back to per-item caption.
        caption = common_caption or item.get("caption", "")
        user_id = item["user_id"]
        source_chat_id = item["chat_id"]
        source_message_id = item["message_id"]

        # Copy to archive channel, injecting the common caption
        sent_message = await bot.copy_message(
            chat_id=target_channel["telegram_channel_id"],
            from_chat_id=source_chat_id,
            message_id=source_message_id,
            caption=caption if caption else None
        )

        if file_type == "photo":
            filename = f"photo_{file_obj.file_unique_id}.jpg"
            mime_type = "image/jpeg"
        elif file_type == "video":
            filename = (
                file_obj.file_name
                or f"video_{file_obj.file_unique_id}.mp4"
            )
            mime_type = file_obj.mime_type or "video/mp4"
        else:
            filename = file_obj.file_name or "untitled"
            mime_type = file_obj.mime_type or "application/octet-stream"

        upload_id = create_upload(
            user_id=user_id,
            channel_id=target_channel["id"],
            caption=caption,          # stored in DB for search
            file_type=file_type,
            telegram_message_id=sent_message.message_id,
            media_group_id=media_group_id
        )

        add_upload_file(
            upload_id=upload_id,
            filename=filename,
            telegram_file_id=file_obj.file_id,
            mime_type=mime_type,
            file_size=file_obj.file_size or 0
        )

        tags = extract_tags_from_caption(caption)
        if tags:
            create_tags(upload_id, tags)

        upload_ids.append(upload_id)

    logger.info(
        f"Album {media_group_id} ({len(items)} items) "
        f"uploaded to channel {target_channel['name']}"
    )

    return upload_ids