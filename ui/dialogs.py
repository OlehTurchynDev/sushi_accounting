import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any, Callable, Dict, Optional, Tuple

from shift import delete_record, find_record, update_record


def find_transaction_in_shift(
    shift: Dict[str, Any], transaction_id: str
) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
    record = find_record(shift.get("income", []), transaction_id)
    if record is not None:
        return "income", record

    record = find_record(shift.get("expenses", []), transaction_id)
    if record is not None:
        return "expenses", record

    return None, None


def show_edit_transaction_dialog(
    root: tk.Tk,
    transaction_id: str,
    current_shift: Dict[str, Any],
    income_categories: list[str],
    expense_categories: list[str],
    update_statistics: Callable[[], None],
    update_history: Callable[[], None],
    save_current_shift: Callable[[], None],
) -> None:
    transaction_type_key, record = find_transaction_in_shift(current_shift, transaction_id)
    if record is None:
        messagebox.showerror("Помилка", "Транзакцію не знайдено.", parent=root)
        return

    transaction_window = tk.Toplevel(root)
    transaction_window.title("Редагувати транзакцію")
    transaction_window.geometry("320x220")
    transaction_window.resizable(False, False)
    transaction_window.grab_set()

    amount_label = ttk.Label(transaction_window, text="Сума (грн):")
    amount_label.pack(padx=16, pady=(16, 4), anchor="w")

    edit_amount_var = tk.StringVar(value=str(record["amount"]))
    edit_amount_entry = ttk.Entry(transaction_window, textvariable=edit_amount_var)
    edit_amount_entry.pack(fill="x", padx=16)
    edit_amount_entry.focus()

    category_label = ttk.Label(transaction_window, text="Категорія:")
    category_label.pack(padx=16, pady=(12, 4), anchor="w")

    edit_category_var = tk.StringVar(value=record["category"])
    categories = income_categories if transaction_type_key == "income" else expense_categories
    edit_category_menu = ttk.Combobox(
        transaction_window,
        textvariable=edit_category_var,
        values=categories,
        state="readonly",
    )
    edit_category_menu.pack(fill="x", padx=16)

    def save_changes() -> None:
        try:
            amount = int(edit_amount_var.get().strip())
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Помилка", "Сума повинна бути цілим числом більшим за нуль.", parent=transaction_window)
            return

        category = edit_category_var.get().strip()
        if not category:
            messagebox.showerror("Помилка", "Оберіть категорію.", parent=transaction_window)
            return

        update_record(current_shift[transaction_type_key], transaction_id, amount, category)
        update_statistics()
        update_history()
        save_current_shift()
        transaction_window.destroy()

    save_button = ttk.Button(transaction_window, text="Зберегти", command=save_changes)
    save_button.pack(pady=18)


def delete_transaction(
    root: tk.Tk,
    transaction_id: str,
    current_shift: Dict[str, Any],
    update_statistics: Callable[[], None],
    update_history: Callable[[], None],
    save_current_shift: Callable[[], None],
) -> None:
    transaction_type_key, record = find_transaction_in_shift(current_shift, transaction_id)
    if record is None:
        messagebox.showerror("Помилка", "Транзакцію не знайдено.", parent=root)
        return

    confirmed = messagebox.askyesno(
        "Підтвердження",
        "Ви дійсно хочете видалити транзакцію?",
        parent=root,
    )
    if not confirmed:
        return

    delete_record(current_shift[transaction_type_key], transaction_id)
    update_statistics()
    update_history()
    save_current_shift()


def show_transaction_actions_dialog(
    root: tk.Tk,
    event: Optional[tk.Event],
    history_tree: ttk.Treeview,
    current_shift: Dict[str, Any],
    income_categories: list[str],
    expense_categories: list[str],
    update_statistics: Callable[[], None],
    update_history: Callable[[], None],
    save_current_shift: Callable[[], None],
) -> None:
    if event is not None:
        clicked_item = history_tree.identify_row(event.y)
        if clicked_item:
            history_tree.selection_set(clicked_item)

    selected_id = history_tree.selection()
    if not selected_id:
        return

    action_window = tk.Toplevel(root)
    action_window.title("Операція з транзакцією")
    action_window.geometry("280x140")
    action_window.resizable(False, False)
    action_window.grab_set()

    message = ttk.Label(
        action_window,
        text="Виберіть дію для обраної транзакції:",
        font=(None, 10),
        padding=(12, 12, 12, 6),
    )
    message.pack(anchor="w")

    action_button_frame = ttk.Frame(action_window, padding=12)
    action_button_frame.pack(fill="x", expand=True)

    edit_action_button = ttk.Button(
        action_button_frame,
        text="Редагувати",
        command=lambda: [action_window.destroy(),
                         show_edit_transaction_dialog(
                             root,
                             selected_id[0],
                             current_shift,
                             income_categories,
                             expense_categories,
                             update_statistics,
                             update_history,
                             save_current_shift,
                         )],
    )
    delete_action_button = ttk.Button(
        action_button_frame,
        text="Видалити",
        command=lambda: [action_window.destroy(),
                         delete_transaction(
                             root,
                             selected_id[0],
                             current_shift,
                             update_statistics,
                             update_history,
                             save_current_shift,
                         )],
    )
    cancel_button = ttk.Button(action_button_frame, text="Скасувати", command=action_window.destroy)

    edit_action_button.pack(fill="x", pady=(0, 6))
    delete_action_button.pack(fill="x", pady=(0, 6))
    cancel_button.pack(fill="x")
