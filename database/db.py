from datetime import datetime
import aiosqlite
from aiogram.types import Message

from config import DATABASE_NAME


async def create_database() -> None:
    async with aiosqlite.connect(DATABASE_NAME) as database:
        await database.execute("PRAGMA foreign_keys = ON")

        await database.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT NOT NULL,
                registered_at TEXT NOT NULL
            )
            """
        )

        await database.commit()


async def register_user(message: Message) -> None:
    user = message.from_user

    if user is None:
        return

    async with aiosqlite.connect(DATABASE_NAME) as database:
        await database.execute(
            """
            INSERT INTO users (
                telegram_id,
                username,
                full_name,
                registered_at
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                username = excluded.username,
                full_name = excluded.full_name
            """,
            (
                user.id,
                user.username,
                user.full_name,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )

        await database.commit()
