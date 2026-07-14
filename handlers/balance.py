from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from database import get_balance
from keyboards import get_main_keyboard
from utils import format_money

router = Router()


@router.message(Command("balance"))
@router.message(F.text == "💰 Поточний баланс")
async def balance_handler(message: Message) -> None:
    if message.from_user is None:
        return

    income, expense, balance = await get_balance(
        message.from_user.id
    )

    if balance > 0:
        balance_icon = "🟢"
    elif balance < 0:
        balance_icon = "🔴"
    else:
        balance_icon = "⚪"

    await message.answer(
        "<b>Ваш фінансовий баланс</b>\n\n"
        f"📈 Загальні доходи: <b>{format_money(income)}</b>\n"
        f"📉 Загальні витрати: <b>{format_money(expense)}</b>\n\n"
        f"{balance_icon} Поточний баланс: "
        f"<b>{format_money(balance)}</b>",
        reply_markup=get_main_keyboard(),
    )
