from core.helpers import format_datetime


async def send_result_info_card(context, chat_id, result):
    """
    Send a small info card AFTER a forwarded file message.
    Shows: filename, channel, date, and upload ID.

    Users interact with the card by replying to it:
      /delete  → confirmation prompt → deletes the file
      /edit [caption]  → updates the caption
    """

    filename = result["filename"] or f"{result['file_type']} file"
    channel_name = result["channel_name"]
    created_at = format_datetime(str(result["created_at"]))
    upload_id = result["id"]
    caption = result.get("caption") or ""

    lines = [
        f"*{filename}*",
        f"📁 {channel_name}  •  🕐 {created_at}",
        f"ID: `#{upload_id}`",
    ]
    if caption:
        lines.append(f"💬 _{caption}_")

    lines.append("")
    lines.append("↩️ _Reply to this card:_ `/delete` or `/edit [caption]`")

    text = "\n".join(lines)

    await context.bot.send_message(
        chat_id=chat_id,
        text=text,
        parse_mode="Markdown",
    )
