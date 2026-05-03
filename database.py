import aiosqlite
from datetime import datetime
from typing import Optional

DB_PATH = "reminders.db"


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("PRAGMA journal_mode=WAL")
        await db.execute("PRAGMA synchronous=NORMAL")
        await db.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id  INTEGER NOT NULL,
                name     TEXT    NOT NULL,
                remind_at TEXT   NOT NULL,
                created_at TEXT  DEFAULT (datetime('now')),
                sent     INTEGER DEFAULT 0
            )
        """)
        await db.commit()


async def add_reminder(chat_id: int, name: str, remind_at: datetime) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "INSERT INTO reminders (chat_id, name, remind_at) VALUES (?, ?, ?)",
            (chat_id, name, remind_at.strftime("%Y-%m-%d %H:%M:%S")),
        )
        await db.commit()
        return cursor.lastrowid


async def get_reminders(chat_id: int, page: int = 0, page_size: int = 5):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        offset = page * page_size
        async with db.execute(
            "SELECT * FROM reminders WHERE chat_id = ? AND sent = 0 ORDER BY remind_at ASC LIMIT ? OFFSET ?",
            (chat_id, page_size, offset),
        ) as cur:
            rows = await cur.fetchall()
        async with db.execute(
            "SELECT COUNT(*) FROM reminders WHERE chat_id = ? AND sent = 0",
            (chat_id,),
        ) as cur:
            total = (await cur.fetchone())[0]
    return list(rows), total


async def delete_reminder(reminder_id: int, chat_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "DELETE FROM reminders WHERE id = ? AND chat_id = ?",
            (reminder_id, chat_id),
        )
        await db.commit()
        return cursor.rowcount > 0


async def get_due_reminders():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        async with db.execute(
            "SELECT * FROM reminders WHERE remind_at <= ? AND sent = 0",
            (now,),
        ) as cur:
            rows = await cur.fetchall()
    return list(rows)


async def mark_sent(reminder_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE reminders SET sent = 1 WHERE id = ?",
            (reminder_id,),
        )
        await db.commit()


async def get_all_reminders_api(page: int = 0, page_size: int = 5):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        offset = page * page_size
        async with db.execute(
            "SELECT * FROM reminders WHERE sent = 0 ORDER BY remind_at ASC LIMIT ? OFFSET ?",
            (page_size, offset),
        ) as cur:
            rows = await cur.fetchall()
        async with db.execute(
            "SELECT COUNT(*) FROM reminders WHERE sent = 0"
        ) as cur:
            total = (await cur.fetchone())[0]
    return list(rows), total


async def delete_reminder_api(reminder_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "DELETE FROM reminders WHERE id = ?",
            (reminder_id,),
        )
        await db.commit()
        return cursor.rowcount > 0
