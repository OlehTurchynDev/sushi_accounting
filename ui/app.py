"""Graphical user interface for Sushi Accounting."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Any, Dict, Optional

from calculations import get_balance, get_total
from shift import add_record, create_shift, get_shift_path, load_shift, save_shift, shift_exists
from ui.dialogs import show_transaction_actions_dialog
from ui.history_panel import create_history_panel, update_history
from ui.styles import configure_styles
from ui.transaction_form import create_transaction_panel


def format_uah(amount: int) -> str:
    return f"{amount} UAH"


def validate_positive_int(value: str) -> int:
    value = value.strip()
    if not value:
        raise ValueError("Введіть суму.")
    try:
        amount = int(value)
    except ValueError:
        raise ValueError("Сума повинна бути цілим числом.")
    if amount <= 0:
        raise ValueError("Сума повинна бути більшою за нуль.")
    return amount


def run_app() -> None:
    current_shift = create_shift()
    if shift_exists(current_shift["date"]):
        current_shift = load_shift(get_shift_path(current_shift["date"]))
    else:
        save_shift(current_shift)

    root = tk.Tk()
    root.title("Суші облік")
    root.geometry("900x560")
    root.minsize(900, 560)
    root.resizable(False, False)
    root.configure(bg="#f4f5f7")

    configure_styles(root)

    header = ttk.Label(root, text="СУШІ ОБЛІК", style="Header.TLabel")
    header.pack(pady=(18, 4))

    shift_label = ttk.Label(root, text=f"Зміна: {current_shift['date']}", background="#f4f5f7", font=(None, 10))
    shift_label.pack(pady=(0, 4))

    shift_file_label = ttk.Label(
        root,
        text=f"Файл зміни: {get_shift_path(current_shift['date']).name}",
        background="#f4f5f7",
        font=(None, 9),
    )
    shift_file_label.pack(pady=(0, 14))

    top_frame = ttk.Frame(root, style="Card.TFrame", padding=16)
    top_frame.pack(fill="x", padx=20, pady=(0, 10))
    top_frame.columnconfigure(0, weight=1)
    top_frame.columnconfigure(1, weight=0)

    stats_frame = ttk.Frame(top_frame, style="Card.TFrame")
    stats_frame.grid(row=0, column=0, sticky="ew")
    stats_frame.columnconfigure((0, 1, 2), weight=1)

    income_title = ttk.Label(stats_frame, text="Дохід", style="StatTitle.TLabel")
    expense_title = ttk.Label(stats_frame, text="Витрати", style="StatTitle.TLabel")
    balance_title = ttk.Label(stats_frame, text="Баланс", style="StatTitle.TLabel")
    income_title.grid(row=0, column=0, padx=12, pady=(0, 4))
    expense_title.grid(row=0, column=1, padx=12, pady=(0, 4))
    balance_title.grid(row=0, column=2, padx=12, pady=(0, 4))

    income_value = ttk.Label(stats_frame, text=format_uah(0), style="StatValue.TLabel")
    expense_value = ttk.Label(stats_frame, text=format_uah(0), style="StatValue.TLabel")
    balance_value = ttk.Label(stats_frame, text=format_uah(0), style="StatValue.TLabel")
    income_value.grid(row=1, column=0, padx=12)
    expense_value.grid(row=1, column=1, padx=12)
    balance_value.grid(row=1, column=2, padx=12)

    income_categories = ["Готівка", "Термінал"]
    expense_categories = [
        "Продукти",
        "ЗП сушистам",
        "ЗП операторам",
        "ЗП кур'єрам",
        "Інші витрати",
    ]

    transaction_form = create_transaction_panel(
        root,
        income_categories,
        expense_categories,
        lambda: add_transaction(),
    )

    amount_var = transaction_form["amount_var"]
    transaction_type = transaction_form["transaction_type"]
    category_var = transaction_form["category_var"]
    update_category_options = transaction_form["update_category_options"]

    def update_statistics() -> None:
        income = get_total(current_shift["income"])
        expenses = get_total(current_shift["expenses"])
        balance = get_balance(current_shift)
        income_value.config(text=format_uah(income))
        expense_value.config(text=format_uah(expenses))
        balance_value.config(text=format_uah(balance))

    def refresh_shift_label() -> None:
        shift_label.config(text=f"Зміна: {current_shift['date']}")
        shift_file_label.config(text=f"Файл зміни: {get_shift_path(current_shift['date']).name}")

    def open_shift_file() -> None:
        nonlocal current_shift
        file_path = filedialog.askopenfilename(
            title="Відкрити зміну",
            initialdir=str(get_shift_path(current_shift["date"]).parent),
            filetypes=[("JSON files", "*.json")],
        )
        if not file_path:
            return
        try:
            loaded_shift = load_shift(file_path)
        except Exception as exc:
            messagebox.showerror("Помилка", f"Не вдалося відкрити зміну: {exc}", parent=root)
            return
        current_shift = loaded_shift
        refresh_shift_label()
        update_statistics()
        update_history(history_tree, current_shift)

    open_shift_button = ttk.Button(top_frame, text="Відкрити зміну", command=open_shift_file, style="Action.TButton")
    open_shift_button.grid(row=0, column=1, sticky="e")

    def save_current_shift() -> None:
        try:
            save_shift(current_shift)
        except Exception as exc:
            messagebox.showerror("Помилка збереження", str(exc), parent=root)

    def on_close() -> None:
        save_current_shift()
        root.destroy()

    def add_transaction() -> None:
        try:
            amount = validate_positive_int(amount_var.get())
        except ValueError as error:
            messagebox.showerror("Помилка", str(error), parent=root)
            return

        category = category_var.get().strip()
        if not category:
            messagebox.showerror("Помилка", "Оберіть категорію.", parent=root)
            return

        if transaction_type.get() == "income":
            add_record(current_shift["income"], amount, category)
        else:
            add_record(current_shift["expenses"], amount, category)

        amount_var.set("")
        update_statistics()
        update_history(history_tree, current_shift)
        save_current_shift()

    main_frame = ttk.Frame(root, style="Card.TFrame", padding=16)
    main_frame.pack(side="right", fill="both", expand=True, padx=(10, 20), pady=(0, 20))

    history_tree = create_history_panel(
        main_frame,
        lambda event: show_transaction_actions_dialog(
            root,
            event,
            history_tree,
            current_shift,
            income_categories,
            expense_categories,
            update_statistics,
            lambda: update_history(history_tree, current_shift),
            save_current_shift,
        ),
    )

    update_category_options()
    update_statistics()
    update_history(history_tree, current_shift)

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()
