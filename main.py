import asyncio
import os

import uvicorn
from dotenv import load_dotenv

load_dotenv()

from api.app import app as fastapi_app
from bot.app import create_application
from database import init_db


async def main():
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise SystemExit("BOT_TOKEN is not set in .env")
    if not os.environ.get("API_KEY"):
        raise SystemExit("API_KEY is not set in .env")
    if not os.environ.get("MY_CHAT_ID"):
        raise SystemExit("MY_CHAT_ID is not set in .env")

    await init_db()

    bot_app = create_application(token)

    config = uvicorn.Config(
        fastapi_app,
        host="127.0.0.1",
        port=int(os.getenv("API_PORT", "8000")),
        log_level="info",
    )
    server = uvicorn.Server(config)

    async with bot_app:
        await bot_app.start()
        await bot_app.updater.start_polling(drop_pending_updates=True)

        await server.serve()  # blocks until Ctrl+C

        await bot_app.updater.stop()
        await bot_app.stop()


if __name__ == "__main__":
    asyncio.run(main())
