import math
from datetime import datetime

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from database import get_reminders

PAGE_SIZE = 5


def _build_page_text(reminders, page: int, total: int) -> str:
    total_pages = math.ceil(total / PAGE_SIZE) or 1
    lines = [f"Напоминания (стр. {page + 1}/{total_pages}, всего: {total}):\n"]
    for i, r in enumerate(reminders, start=page * PAGE_SIZE + 1):
        dt = datetime.strptime(r["remind_at"], "%Y-%m-%d %H:%M:%S")
        lines.append(f"{i}. [#{r['id']}] {r['name']}\n   {dt.strftime('%d.%m.%Y %H:%M')}")
    return "\n".join(lines)


def _nav_keyboard(page: int, total: int) -> InlineKeyboardMarkup | None:
    total_pages = math.ceil(total / PAGE_SIZE) or 1
    buttons = []
    if page > 0:
        buttons.append(InlineKeyboardButton("Пред.", callback_data=f"list:{page - 1}"))
    if page < total_pages - 1:
        buttons.append(InlineKeyboardButton("След.", callback_data=f"list:{page + 1}"))
    return InlineKeyboardMarkup([buttons]) if buttons else None


async def list_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    reminders, total = await get_reminders(chat_id, 0, PAGE_SIZE)

    if not reminders:
        await update.message.reply_text("У вас нет активных напоминаний.")
        return

    text = _build_page_text(reminders, 0, total)
    await update.message.reply_text(text, reply_markup=_nav_keyboard(0, total))


async def page_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    page = int(query.data.split(":")[1])
    chat_id = update.effective_chat.id
    reminders, total = await get_reminders(chat_id, page, PAGE_SIZE)

    if not reminders:
        await query.edit_message_text("Напоминания не найдены.")
        return

    text = _build_page_text(reminders, page, total)
    await query.edit_message_text(text, reply_markup=_nav_keyboard(page, total))


def get_list_handlers():
    return [
        CommandHandler("list", list_start),
        CallbackQueryHandler(page_callback, pattern=r"^list:\d+$"),
    ]
