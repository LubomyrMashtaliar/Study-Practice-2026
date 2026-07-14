import html
from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from database import register_user
from keyboards import get_main_keyboard
from utils import get_help_text

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    await register_user(message)

    user_name = "користувачу"

    if message.from_user is not None:
        user_name = html.escape(message.from_user.first_name)

    await message.answer(
        f"Вітаю, <b>{user_name}</b>!\n\n"
        "Я <b>Finance Assistant</b> — бот для обліку "
        "особистих доходів і витрат.\n\n"
        "Оберіть потрібну дію в меню.",
        reply_markup=get_main_keyboard(),
    )


@router.message(Command("help"))
@router.message(F.text == "ℹ️ Допомога")
async def help_handler(message: Message) -> None:
    await message.answer(
        get_help_text(),
        reply_markup=get_main_keyboard(),
    )


@router.message(Command("cancel"))
@router.message(F.text == "❌ Скасувати")
async def cancel_handler(message: Message, state: FSMContext) -> None:
    current_state = await state.get_state()

    if current_state is None:
        await message.answer(
            "Зараз немає активної операції.",
            reply_markup=get_main_keyboard(),
        )
        return

    await state.clear()

    await message.answer(
        "Операцію скасовано.",
        reply_markup=get_main_keyboard(),
    )
