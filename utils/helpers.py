def parse_amount(text: str) -> float | None:
    normalized_text = (
        text.strip()
        .replace(" ", "")
        .replace(",", ".")
    )

    try:
        amount = float(normalized_text)
    except ValueError:
        return None

    if amount <= 0:
        return None

    return round(amount, 2)


def format_money(amount: float) -> str:
    return f"{amount:,.2f}".replace(",", " ") + " грн"


def get_help_text() -> str:
    return (
        "<b>Finance Assistant</b> — бот для ведення особистого бюджету.\n\n"
        "<b>Основні можливості:</b>\n"
        "• додавання доходів;\n"
        "• додавання витрат;\n"
        "• перегляд поточного балансу;\n"
        "• перегляд останніх операцій;\n"
        "• статистика витрат за категоріями;\n"
        "• видалення помилково доданих операцій.\n\n"
        "<b>Команди:</b>\n"
        "/start — запустити бота;\n"
        "/help — показати довідку;\n"
        "/balance — показати баланс;\n"
        "/history — показати історію;\n"
        "/stats — показати статистику;\n"
        "/cancel — скасувати поточну дію."
    )
