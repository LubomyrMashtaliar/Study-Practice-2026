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

        await database.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                transaction_type TEXT NOT NULL
                    CHECK(transaction_type IN ('income', 'expense')),
                amount REAL NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                comment TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id)
                    REFERENCES users(telegram_id)
                    ON DELETE CASCADE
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


async def save_transaction(
    user_id: int,
    transaction_type: str,
    amount: float,
    category: str,
    comment: str,
) -> None:
    async with aiosqlite.connect(DATABASE_NAME) as database:
        await database.execute(
            """
            INSERT INTO transactions (
                user_id,
                transaction_type,
                amount,
                category,
                comment,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                transaction_type,
                amount,
                category,
                comment,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )

        await database.commit()


async def get_balance(user_id: int) -> tuple[float, float, float]:
    async with aiosqlite.connect(DATABASE_NAME) as database:
        cursor = await database.execute(
            """
            SELECT
                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'income'
                            THEN amount
                            ELSE 0
                        END
                    ),
                    0
                ) AS total_income,
                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'expense'
                            THEN amount
                            ELSE 0
                        END
                    ),
                    0
                ) AS total_expense
            FROM transactions
            WHERE user_id = ?
            """,
            (user_id,),
        )

        row = await cursor.fetchone()

    income = float(row[0]) if row else 0.0
    expense = float(row[1]) if row else 0.0
    balance = income - expense

    return income, expense, balance


async def get_last_transactions(
    user_id: int,
    limit: int = 10,
) -> list[tuple]:
    async with aiosqlite.connect(DATABASE_NAME) as database:
        cursor = await database.execute(
            """
            SELECT
                id,
                transaction_type,
                amount,
                category,
                comment,
                created_at
            FROM transactions
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit),
        )

        rows = await cursor.fetchall()

    return rows


async def get_expense_statistics(user_id: int) -> list[tuple]:
    async with aiosqlite.connect(DATABASE_NAME) as database:
        cursor = await database.execute(
            """
            SELECT
                category,
                SUM(amount) AS category_total
            FROM transactions
            WHERE user_id = ?
              AND transaction_type = 'expense'
            GROUP BY category
            ORDER BY category_total DESC
            """,
            (user_id,),
        )

        rows = await cursor.fetchall()

    return rows


async def delete_transaction(
    user_id: int,
    transaction_id: int,
) -> bool:
    async with aiosqlite.connect(DATABASE_NAME) as database:
        cursor = await database.execute(
            """
            DELETE FROM transactions
            WHERE id = ? AND user_id = ?
            """,
            (transaction_id, user_id),
        )

        await database.commit()

        return cursor.rowcount > 0
