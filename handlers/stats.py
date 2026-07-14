import html
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from database import get_expense_statistics
from keyboards import get_main_keyboard
from utils import format_money

router = Router()


@router.message(Command("stats"))
@router.message(F.text == "📊 Статистика")
async def statistics_handler(message: Message) -> None:
    if message.from_user is None:
        return

    statistics = await get_expense_statistics(
        message.from_user.id
    )

    if not statistics:
        await message.answer(
            "Для формування статистики потрібно додати хоча б одну витрату.",
            reply_markup=get_main_keyboard(),
        )
        return

    total_expenses = sum(float(row[1]) for row in statistics)

    lines = ["<b>Статистика витрат за категоріями</b>\n"]

    for category, category_total in statistics:
        category_total = float(category_total)

        percentage = (
            category_total / total_expenses * 100
            if total_expenses > 0
            else 0
        )

        safe_category = html.escape(category)

        lines.append(
            f"• <b>{safe_category}</b>: "
            f"{format_money(category_total)} "
            f"({percentage:.1f}%)"
        )

    lines.append(
        f"\n📉 Загальна сума витрат: "
        f"<b>{format_money(total_expenses)}</b>"
    )

    await message.answer(
        "\n".join(lines),
        reply_markup=get_main_keyboard(),
    )
