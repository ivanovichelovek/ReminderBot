import math
from datetime import datetime

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from database import delete_reminder, get_reminders

PAGE_SIZE = 5


def _build_keyboard(reminders, page: int, total: int) -> InlineKeyboardMarkup:
    total_pages = math.ceil(total / PAGE_SIZE) or 1
    keyboard = []

    for r in reminders:
        dt = datetime.strptime(r["remind_at"], "%Y-%m-%d %H:%M:%S")
        label = f"[#{r['id']}] {r['name']} — {dt.strftime('%d.%m %H:%M')}"
        keyboard.append([InlineKeyboardButton(label, callback_data=f"del:{r['id']}")])

    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton("Пред.", callback_data=f"delpage:{page - 1}"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton("След.", callback_data=f"delpage:{page + 1}"))
    if nav:
        keyboard.append(nav)

    keyboard.append([InlineKeyboardButton("Отмена", callback_data="delcancel")])
    return InlineKeyboardMarkup(keyboard)


async def delete_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    reminders, total = await get_reminders(chat_id, 0, PAGE_SIZE)

    if not reminders:
        await update.message.reply_text("У вас нет активных напоминаний.")
        return

    total_pages = math.ceil(total / PAGE_SIZE) or 1
    text = f"Выберите напоминание для удаления (стр. 1/{total_pages}):"
    await update.message.reply_text(text, reply_markup=_build_keyboard(reminders, 0, total))


async def delete_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    reminder_id = int(query.data.split(":")[1])
    chat_id = update.effective_chat.id
    deleted = await delete_reminder(reminder_id, chat_id)

    if deleted:
        await query.edit_message_text(f"Напоминание #{reminder_id} удалено.")
    else:
        await query.edit_message_text(f"Напоминание #{reminder_id} не найдено.")


async def delete_page_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    page = int(query.data.split(":")[1])
    chat_id = update.effective_chat.id
    reminders, total = await get_reminders(chat_id, page, PAGE_SIZE)

    if not reminders:
        await query.edit_message_text("Напоминания не найдены.")
        return

    total_pages = math.ceil(total / PAGE_SIZE) or 1
    text = f"Выберите напоминание для удаления (стр. {page + 1}/{total_pages}):"
    await query.edit_message_text(text, reply_markup=_build_keyboard(reminders, page, total))


async def delete_cancel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("Отменено.")


def get_delete_handlers():
    return [
        CommandHandler("delete", delete_start),
        CallbackQueryHandler(delete_callback, pattern=r"^del:\d+$"),
        CallbackQueryHandler(delete_page_callback, pattern=r"^delpage:\d+$"),
        CallbackQueryHandler(delete_cancel_callback, pattern=r"^delcancel$"),
    ]
