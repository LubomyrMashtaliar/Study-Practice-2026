from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def get_main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="➕ Додати дохід"),
                KeyboardButton(text="➖ Додати витрату"),
            ],
            [
                KeyboardButton(text="💰 Поточний баланс"),
                KeyboardButton(text="📊 Статистика"),
            ],
            [
                KeyboardButton(text="📋 Історія операцій"),
                KeyboardButton(text="🗑 Видалити операцію"),
            ],
            [
                KeyboardButton(text="ℹ️ Допомога"),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder="Оберіть потрібну дію",
    )


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="❌ Скасувати")],
        ],
        resize_keyboard=True,
    )
