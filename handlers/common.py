from aiogram import Router
from aiogram.types import Message

from keyboards import get_main_keyboard

router = Router()


@router.message()
async def unknown_message_handler(message: Message) -> None:
    await message.answer(
        "Я не розумію цю команду.\n"
        "Скористайтеся кнопками меню або командою /help.",
        reply_markup=get_main_keyboard(),
    )
