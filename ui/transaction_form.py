import tkinter as tk
from tkinter import ttk
from typing import Any


def create_transaction_panel(
    parent: tk.Widget,
    income_categories: list[str],
    expense_categories: list[str],
    on_submit: Any,
) -> dict[str, Any]:
    left_panel = ttk.Frame(parent, style="Card.TFrame", padding=16)
    left_panel.pack(side="left", fill="y", padx=(20, 10), pady=(0, 20))
    left_panel.configure(width=260)

    action_title = ttk.Label(
        left_panel,
        text="Нова транзакція",
        font=(None, 12, "bold"),
        background="#ffffff",
    )
    action_title.pack(anchor="w", pady=(0, 12))

    amount_label = ttk.Label(left_panel, text="Сума (грн):", background="#ffffff")
    amount_label.pack(anchor="w", pady=(8, 4))

    amount_var = tk.StringVar()
    amount_entry = ttk.Entry(left_panel, textvariable=amount_var, font=(None, 11))
    amount_entry.pack(fill="x")

    type_label = ttk.Label(left_panel, text="Тип транзакції:", background="#ffffff")
    type_label.pack(anchor="w", pady=(12, 4))

    transaction_type = tk.StringVar(value="income")
    income_radio = ttk.Radiobutton(left_panel, text="Дохід", variable=transaction_type, value="income")
    expense_radio = ttk.Radiobutton(left_panel, text="Витрати", variable=transaction_type, value="expense")
    income_radio.pack(anchor="w")
    expense_radio.pack(anchor="w")

    category_label = ttk.Label(left_panel, text="Категорія:", background="#ffffff")
    category_label.pack(anchor="w", pady=(12, 4))

    category_var = tk.StringVar(value=income_categories[0])
    category_menu = ttk.Combobox(
        left_panel,
        textvariable=category_var,
        values=income_categories,
        state="readonly",
        font=(None, 11),
    )
    category_menu.pack(fill="x")

    button_frame = ttk.Frame(left_panel, style="Card.TFrame")
    button_frame.pack(fill="x", pady=(16, 0))

    add_button = ttk.Button(button_frame, text="Додати", style="Action.TButton", command=on_submit)
    add_button.pack(fill="x")

    def update_category_options() -> None:
        categories = income_categories if transaction_type.get() == "income" else expense_categories
        category_menu.config(values=categories)
        category_var.set(categories[0])

    transaction_type.trace_add("write", lambda *_: update_category_options())
    update_category_options()

    return {
        "frame": left_panel,
        "amount_var": amount_var,
        "transaction_type": transaction_type,
        "category_var": category_var,
        "update_category_options": update_category_options,
    }
