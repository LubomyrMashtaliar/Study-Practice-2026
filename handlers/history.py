import html
from datetime import datetime
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from database import get_last_transactions
from keyboards import get_main_keyboard
from utils import format_money

router = Router()


@router.message(Command("history"))
@router.message(F.text == "📋 Історія операцій")
async def history_handler(message: Message) -> None:
    if message.from_user is None:
        return

    transactions = await get_last_transactions(
        message.from_user.id,
        limit=10,
    )

    if not transactions:
        await message.answer(
            "Історія операцій поки що порожня.",
            reply_markup=get_main_keyboard(),
        )
        return

    lines = ["<b>Останні 10 операцій</b>\n"]

    for transaction in transactions:
        (
            transaction_id,
            transaction_type,
            amount,
            category,
            comment,
            created_at,
        ) = transaction

        if transaction_type == "income":
            icon = "🟢"
            operation_name = "Дохід"
            sign = "+"
        else:
            icon = "🔴"
            operation_name = "Витрата"
            sign = "-"

        safe_category = html.escape(category)
        safe_comment = html.escape(comment) if comment else "без коментаря"

        try:
            formatted_date = datetime.strptime(
                created_at,
                "%Y-%m-%d %H:%M:%S",
            ).strftime("%d.%m.%Y %H:%M")
        except ValueError:
            formatted_date = created_at

        lines.append(
            f"{icon} <b>№{transaction_id} — {operation_name}</b>\n"
            f"Сума: <b>{sign}{format_money(amount)}</b>\n"
            f"Категорія: {safe_category}\n"
            f"Коментар: {safe_comment}\n"
            f"Дата: {formatted_date}\n"
        )

    await message.answer(
        "\n".join(lines),
        reply_markup=get_main_keyboard(),
    )
