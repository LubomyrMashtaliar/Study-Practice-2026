import html
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from database import save_transaction
from keyboards import get_cancel_keyboard, get_main_keyboard
from states import AddTransaction
from utils import format_money, parse_amount

router = Router()


@router.message(F.text == "➕ Додати дохід")
async def add_income_handler(
    message: Message,
    state: FSMContext,
) -> None:
    await state.clear()
    await state.update_data(transaction_type="income")
    await state.set_state(AddTransaction.amount)

    await message.answer(
        "Введіть суму доходу в гривнях.\n\n"
        "Наприклад: <code>1500</code> або <code>1500.50</code>",
        reply_markup=get_cancel_keyboard(),
    )


@router.message(F.text == "➖ Додати витрату")
async def add_expense_handler(
    message: Message,
    state: FSMContext,
) -> None:
    await state.clear()
    await state.update_data(transaction_type="expense")
    await state.set_state(AddTransaction.amount)

    await message.answer(
        "Введіть суму витрати в гривнях.\n\n"
        "Наприклад: <code>250</code> або <code>250.75</code>",
        reply_markup=get_cancel_keyboard(),
    )


@router.message(AddTransaction.amount)
async def process_amount_handler(
    message: Message,
    state: FSMContext,
) -> None:
    if message.text is None:
        await message.answer("Введіть суму текстом.")
        return

    amount = parse_amount(message.text)

    if amount is None:
        await message.answer(
            "Некоректна сума.\n\n"
            "Введіть додатне число, наприклад: "
            "<code>500</code> або <code>500.50</code>."
        )
        return

    await state.update_data(amount=amount)
    await state.set_state(AddTransaction.category)

    await message.answer(
        "Введіть категорію операції.\n\n"
        "Наприклад: <code>Зарплата</code>, <code>Продукти</code>, "
        "<code>Транспорт</code> або <code>Навчання</code>."
    )


@router.message(AddTransaction.category)
async def process_category_handler(
    message: Message,
    state: FSMContext,
) -> None:
    if message.text is None:
        await message.answer("Введіть назву категорії текстом.")
        return

    category = message.text.strip()

    if len(category) < 2:
        await message.answer(
            "Назва категорії занадто коротка. Спробуйте ще раз."
        )
        return

    if len(category) > 50:
        await message.answer(
            "Назва категорії не повинна перевищувати 50 символів."
        )
        return

    await state.update_data(category=category)
    await state.set_state(AddTransaction.comment)

    await message.answer(
        "Введіть коментар до операції.\n\n"
        "Якщо коментар не потрібний, введіть знак <code>-</code>."
    )


@router.message(AddTransaction.comment)
async def process_comment_handler(
    message: Message,
    state: FSMContext,
) -> None:
    if message.text is None:
        await message.answer("Введіть коментар текстом або знак «-».")
        return

    comment = message.text.strip()

    if len(comment) > 200:
        await message.answer(
            "Коментар не повинен перевищувати 200 символів."
        )
        return

    if comment == "-":
        comment = ""

    data = await state.get_data()

    transaction_type = data["transaction_type"]
    amount = data["amount"]
    category = data["category"]

    if message.from_user is None:
        await state.clear()
        await message.answer("Не вдалося визначити користувача.")
        return

    await save_transaction(
        user_id=message.from_user.id,
        transaction_type=transaction_type,
        amount=amount,
        category=category,
        comment=comment,
    )

    operation_name = (
        "дохід"
        if transaction_type == "income"
        else "витрату"
    )

    operation_icon = (
        "🟢"
        if transaction_type == "income"
        else "🔴"
    )

    comment_text = html.escape(comment) if comment else "немає"
    safe_category = html.escape(category)

    await state.clear()

    await message.answer(
        f"{operation_icon} <b>Операцію успішно збережено!</b>\n\n"
        f"<b>Тип:</b> {operation_name}\n"
        f"<b>Сума:</b> {format_money(amount)}\n"
        f"<b>Категорія:</b> {safe_category}\n"
        f"<b>Коментар:</b> {comment_text}",
        reply_markup=get_main_keyboard(),
    )
