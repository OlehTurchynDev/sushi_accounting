"""Console interaction for Sushi Accounting."""

from shift import Shift
from calculations import calculate_shift_financials


def prompt_float(prompt, default=0.0):
    """Prompt the user for a floating-point value."""
    while True:
        value = input(prompt).strip()
        if value == "":
            return float(default)
        try:
            return float(value)
        except ValueError:
            print("Будь ласка, введіть число.")


def prompt_text(prompt, default=""):
    """Prompt the user for a text value."""
    value = input(prompt).strip()
    return value if value else default


def read_shift_data():
    """Read shift data from the console."""
    print("Введіть дані зміни. Натисніть Enter, щоб прийняти значення за замовчуванням у дужках.")
    date = prompt_text("Дата зміни (YYYY-MM-DD): ", "today")
    sales = prompt_float("Загальні продажі: ", 0.0)
    food_cost = prompt_float("Витрати на продукти: ", 0.0)
    labor_hours = prompt_float("Відпрацьовані години: ", 0.0)
    labor_rate = prompt_float("Середня вартість години праці: ", 0.0)
    tips = prompt_float("Чаїв: ", 0.0)
    other_expenses = prompt_float("Інші витрати: ", 0.0)
    return Shift(
        date=date,
        sales=sales,
        food_cost=food_cost,
        labor_hours=labor_hours,
        labor_rate=labor_rate,
        tips=tips,
        other_expenses=other_expenses,
    )


def display_summary(shift, summary):
    """Display a summary of the shift results."""
    print(f"\nПідсумки зміни за {shift.date}:")
    print(f"  Продажі: {summary['sales']:.2f}")
    print(f"  Витрати на продукти: {summary['food_cost']:.2f}")
    print(f"  Валова прибуток: {summary['gross_profit']:.2f}")
    print(f"  Витрати на працю: {summary['labor_cost']:.2f}")
    print(f"  Чаї: {summary['tips']:.2f}")
    print(f"  Інші витрати: {summary['other_expenses']:.2f}")
    print(f"  Чистий прибуток: {summary['net_profit']:.2f}")
    print(f"  Рентабельність: {summary['profit_margin_percent']:.2f}%")


def run_accounting():
    """Run the interactive accounting flow."""
    shift = read_shift_data()
    summary = calculate_shift_financials(shift)
    display_summary(shift, summary)
