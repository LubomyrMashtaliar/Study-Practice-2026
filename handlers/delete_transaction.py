import html
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from database import delete_transaction, get_last_transactions
from keyboards import get_cancel_keyboard, get_main_keyboard
from states import DeleteTransaction
from utils import format_money

router = Router()


@router.message(F.text == "🗑 Видалити операцію")
async def delete_start_handler(
    message: Message,
    state: FSMContext,
) -> None:
    if message.from_user is None:
        return

    transactions = await get_last_transactions(
        message.from_user.id,
        limit=10,
    )

    if not transactions:
        await message.answer(
            "Немає операцій, які можна видалити.",
            reply_markup=get_main_keyboard(),
        )
        return

    lines = [
        "<b>Оберіть операцію для видалення</b>\n",
        "Останні операції:",
    ]

    for transaction in transactions:
        (
            transaction_id,
            transaction_type,
            amount,
            category,
            _comment,
            _created_at,
        ) = transaction

        icon = "🟢" if transaction_type == "income" else "🔴"
        safe_category = html.escape(category)

        lines.append(
            f"{icon} №{transaction_id}: "
            f"{format_money(float(amount))} — {safe_category}"
        )

    lines.append(
        "\nВведіть номер операції, наприклад: <code>5</code>"
    )

    await state.set_state(DeleteTransaction.transaction_id)

    await message.answer(
        "\n".join(lines),
        reply_markup=get_cancel_keyboard(),
    )


@router.message(DeleteTransaction.transaction_id)
async def delete_process_handler(
    message: Message,
    state: FSMContext,
) -> None:
    if message.text is None or not message.text.strip().isdigit():
        await message.answer(
            "Введіть числовий номер операції, наприклад: <code>5</code>."
        )
        return

    if message.from_user is None:
        await state.clear()
        return

    transaction_id = int(message.text.strip())

    deleted = await delete_transaction(
        user_id=message.from_user.id,
        transaction_id=transaction_id,
    )

    await state.clear()

    if deleted:
        await message.answer(
            f"Операцію №{transaction_id} успішно видалено.",
            reply_markup=get_main_keyboard(),
        )
    else:
        await message.answer(
            "Операцію з таким номером не знайдено.",
            reply_markup=get_main_keyboard(),
        )
