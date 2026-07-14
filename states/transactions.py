from aiogram.fsm.state import State, StatesGroup


class AddTransaction(StatesGroup):
    amount = State()
    category = State()
    comment = State()


class DeleteTransaction(StatesGroup):
    transaction_id = State()
