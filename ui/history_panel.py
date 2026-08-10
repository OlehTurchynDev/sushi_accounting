import tkinter as tk
from tkinter import ttk
from typing import Any, Dict, Optional


def create_history_panel(parent: tk.Widget, on_double_click: Any) -> ttk.Treeview:
    history_container = ttk.Frame(parent, style="Card.TFrame")
    history_container.pack(fill="both", expand=True, pady=(10, 0))

    history_title = ttk.Label(
        history_container,
        text="Історія транзакцій",
        font=(None, 12, "bold"),
        background="#ffffff",
    )
    history_title.pack(anchor="w")

    helper_label = ttk.Label(
        history_container,
        text="Подвійне натискання на рядок відкриває меню Редагувати / Видалити",
        background="#ffffff",
        font=(None, 9),
    )
    helper_label.pack(anchor="w", pady=(6, 0))

    columns = ("date", "type", "category", "amount")
    history_tree = ttk.Treeview(
        history_container,
        columns=columns,
        show="headings",
        selectmode="browse",
    )
    history_tree.heading("date", text="Час")
    history_tree.heading("type", text="Тип")
    history_tree.heading("category", text="Категорія")
    history_tree.heading("amount", text="Сума")
    history_tree.column("date", width=90, anchor="center", minwidth=70)
    history_tree.column("type", width=100, anchor="center", minwidth=80)
    history_tree.column("category", width=200, anchor="w", minwidth=120)
    history_tree.column("amount", width=120, anchor="e", minwidth=100)

    history_tree.pack(side="left", fill="both", expand=True)

    tree_scroll = ttk.Scrollbar(history_container, orient="vertical", command=history_tree.yview)
    tree_scroll.pack(side="right", fill="y")
    history_tree.configure(yscrollcommand=tree_scroll.set)

    history_tree.bind("<Double-1>", on_double_click)
    return history_tree


def update_history(history_tree: ttk.Treeview, current_shift: Dict[str, Any]) -> None:
    history_tree.delete(*history_tree.get_children())
    all_transactions = [
        ("Дохід", record) for record in current_shift["income"]
    ] + [
        ("Витрати", record) for record in current_shift["expenses"]
    ]
    all_transactions.sort(key=lambda item: item[1]["date"])
    for transaction_type_label, record in all_transactions:
        sign = "+" if transaction_type_label == "Дохід" else "-"
        transaction_time = record["date"].split(" ")[-1]
        history_tree.insert(
            "",
            "end",
            iid=record["id"],
            values=(
                transaction_time,
                transaction_type_label,
                record["category"],
                f"{sign}{record['amount']} грн",
            ),
        )


def get_selected_transaction_id(history_tree: ttk.Treeview) -> Optional[str]:
    selection = history_tree.selection()
    return selection[0] if selection else None
