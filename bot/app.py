import asyncio

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from bot.handlers.add import get_add_handler
from bot.handlers.delete import get_delete_handlers
from bot.handlers.list_reminders import get_list_handlers
from database import get_due_reminders, mark_sent


async def _check_reminders(context: ContextTypes.DEFAULT_TYPE):
    due = await get_due_reminders()
    for reminder in due:
        try:
            await context.bot.send_message(
                chat_id=reminder["chat_id"],
                text=f"Напоминание!\n[#{reminder['id']}] {reminder['name']}",
            )
            await mark_sent(reminder["id"])
            await asyncio.sleep(0.1)
        except Exception as e:
            print(f"[scheduler] failed to send reminder #{reminder['id']}: {e}")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    await update.message.reply_text(
        f"Привет! Я бот-напоминалка.\n\n"
        f"Команды:\n"
        f"/add — добавить напоминание\n"
        f"/list — список напоминаний\n"
        f"/delete — удалить напоминание\n\n"
        f"Ваш chat ID: {chat_id}"
    )


def create_application(token: str) -> Application:
    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(get_add_handler())
    for h in get_list_handlers():
        app.add_handler(h)
    for h in get_delete_handlers():
        app.add_handler(h)

    app.job_queue.run_repeating(_check_reminders, interval=60, first=10)

    return app
