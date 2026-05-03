from datetime import datetime

from telegram import Update
from telegram.ext import (
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from database import add_reminder

WAITING_NAME, WAITING_DATETIME = range(2)

DATETIME_FORMATS = [
    "%d.%m.%Y %H:%M",
    "%d.%m.%Y %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%d %H:%M:%S",
    "%d/%m/%Y %H:%M",
]


def _parse_dt(text: str) -> datetime | None:
    for fmt in DATETIME_FORMATS:
        try:
            return datetime.strptime(text.strip(), fmt)
        except ValueError:
            continue
    return None


async def add_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Введите название напоминания:")
    return WAITING_NAME


async def receive_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["reminder_name"] = update.message.text.strip()
    await update.message.reply_text(
        "Введите дату и время напоминания.\n"
        "Формат: ДД.ММ.ГГГГ ЧЧ:ММ\n"
        "Например: 04.05.2026 15:00\n\n"
        "Или /cancel для отмены."
    )
    return WAITING_DATETIME


async def receive_datetime(update: Update, context: ContextTypes.DEFAULT_TYPE):
    remind_at = _parse_dt(update.message.text)

    if not remind_at:
        await update.message.reply_text(
            "Неверный формат. Попробуйте: ДД.ММ.ГГГГ ЧЧ:ММ\n"
            "Например: 04.05.2026 15:00"
        )
        return WAITING_DATETIME

    if remind_at <= datetime.now():
        await update.message.reply_text("Дата должна быть в будущем. Введите снова:")
        return WAITING_DATETIME

    name = context.user_data["reminder_name"]
    chat_id = update.effective_chat.id
    reminder_id = await add_reminder(chat_id, name, remind_at)

    await update.message.reply_text(
        f"Напоминание добавлено!\n"
        f"[#{reminder_id}] {name}\n"
        f"Время: {remind_at.strftime('%d.%m.%Y %H:%M')}"
    )
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Отменено.")
    return ConversationHandler.END


def get_add_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CommandHandler("add", add_start)],
        states={
            WAITING_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_name)],
            WAITING_DATETIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_datetime)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
