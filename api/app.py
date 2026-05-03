import math
import os
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel

from database import (
    add_reminder,
    delete_reminder_api,
    get_all_reminders_api,
)

app = FastAPI(title="ReminderBot API", docs_url="/docs")

_API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=True)

DATETIME_FORMATS = [
    "%d.%m.%Y %H:%M",
    "%d.%m.%Y %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%d %H:%M:%S",
]


def _verify(key: str = Security(_API_KEY_HEADER)):
    if key != os.environ["API_KEY"]:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return key


def _parse_dt(text: str) -> datetime | None:
    for fmt in DATETIME_FORMATS:
        try:
            return datetime.strptime(text.strip(), fmt)
        except ValueError:
            continue
    return None


class ReminderIn(BaseModel):
    name: str
    remind_at: str


@app.post("/reminders", status_code=201)
async def create_reminder(body: ReminderIn, _=Depends(_verify)):
    chat_id_raw = os.environ.get("MY_CHAT_ID")
    if not chat_id_raw:
        raise HTTPException(status_code=500, detail="MY_CHAT_ID not configured")

    dt = _parse_dt(body.remind_at)
    if not dt:
        raise HTTPException(status_code=400, detail="Invalid datetime format. Use DD.MM.YYYY HH:MM")
    if dt <= datetime.now():
        raise HTTPException(status_code=400, detail="remind_at must be in the future")

    rid = await add_reminder(int(chat_id_raw), body.name, dt)
    return {"id": rid, "name": body.name, "remind_at": dt.strftime("%Y-%m-%d %H:%M:%S")}


@app.get("/reminders")
async def list_reminders(page: int = 0, _=Depends(_verify)):
    reminders, total = await get_all_reminders_api(page)
    total_pages = math.ceil(total / 5) if total else 1
    return {
        "page": page,
        "total": total,
        "total_pages": total_pages,
        "reminders": [dict(r) for r in reminders],
    }


@app.delete("/reminders/{reminder_id}")
async def delete_reminder_endpoint(reminder_id: int, _=Depends(_verify)):
    deleted = await delete_reminder_api(reminder_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Reminder not found")
    return {"deleted": reminder_id}
