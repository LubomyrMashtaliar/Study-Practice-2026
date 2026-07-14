import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import BOT_TOKEN, setup_logging
from database import create_database
from handlers import router as main_router


async def main() -> None:
    setup_logging()

    if not BOT_TOKEN:
        raise ValueError(
            "Не знайдено BOT_TOKEN. "
            "Створіть файл .env і додайте токен бота."
        )

    await create_database()

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML,
        ),
    )

    dispatcher = Dispatcher()
    dispatcher.include_router(main_router)

    logging.info("Finance Assistant запущено")

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dispatcher.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Роботу бота завершено")
