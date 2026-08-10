"""Shift data definitions for sushi accounting."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

DATA_FOLDER = Path(__file__).resolve().parent / "shifts"


class Shift:
    """A single shift of restaurant revenue and costs."""

    def __init__(
        self,
        date="today",
        sales=0.0,
        food_cost=0.0,
        labor_hours=0.0,
        labor_rate=0.0,
        tips=0.0,
        other_expenses=0.0,
    ):
        self.date = str(date)
        self.sales = float(sales)
        self.food_cost = float(food_cost)
        self.labor_hours = float(labor_hours)
        self.labor_rate = float(labor_rate)
        self.tips = float(tips)
        self.other_expenses = float(other_expenses)


def ensure_shift_folder() -> None:
    """Create the folder where shift files are stored."""
    DATA_FOLDER.mkdir(parents=True, exist_ok=True)


def format_shift_date(date: Optional[str] = None) -> str:
    """Return a shift date string in YYYY-MM-DD format."""
    if date is None:
        return datetime.now().strftime("%Y-%m-%d")
    try:
        parsed = datetime.strptime(date, "%Y-%m-%d")
        return parsed.strftime("%Y-%m-%d")
    except ValueError:
        try:
            parsed = datetime.strptime(date, "%d.%m.%Y")
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must be YYYY-MM-DD or DD.MM.YYYY")


def get_shift_path(date: str) -> Path:
    """Return the file path for a shift file by date."""
    formatted_date = format_shift_date(date)
    ensure_shift_folder()
    return DATA_FOLDER / f"{formatted_date}.json"


def create_shift(date: Optional[str] = None) -> Dict[str, Any]:
    """Create a new shift with empty income and expense history."""
    date = format_shift_date(date)
    return {"date": date, "income": [], "expenses": []}


def create_transaction(amount: int, category: str) -> Dict[str, Any]:
    """Create a transaction record with the current timestamp and category."""
    return {
        "id": uuid.uuid4().hex,
        "amount": amount,
        "category": str(category),
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def add_record(records: List[Dict[str, Any]], amount: int, category: str) -> None:
    """Add an income or expense transaction to a records list."""
    if not isinstance(amount, int):
        raise TypeError("Amount must be an integer.")
    if amount <= 0:
        raise ValueError("Amount must be a positive integer.")
    records.append(create_transaction(amount, category))


def find_record(records: List[Dict[str, Any]], record_id: str) -> Optional[Dict[str, Any]]:
    """Return a transaction record by its id."""
    for record in records:
        if record.get("id") == record_id:
            return record
    return None


def update_record(records: List[Dict[str, Any]], record_id: str, amount: int, category: str) -> None:
    """Update an existing transaction record."""
    record = find_record(records, record_id)
    if record is None:
        raise ValueError("Transaction not found.")
    if not isinstance(amount, int):
        raise TypeError("Amount must be an integer.")
    if amount <= 0:
        raise ValueError("Amount must be a positive integer.")
    record["amount"] = amount
    record["category"] = str(category)


def delete_record(records: List[Dict[str, Any]], record_id: str) -> None:
    """Remove a transaction record by its id."""
    for index, record in enumerate(records):
        if record.get("id") == record_id:
            del records[index]
            return
    raise ValueError("Transaction not found.")


def save_shift(shift: Dict[str, Any]) -> None:
    """Save the current shift data to a JSON file."""
    path = get_shift_path(shift["date"])
    with path.open("w", encoding="utf-8") as handle:
        json.dump(shift, handle, ensure_ascii=False, indent=2)


def ensure_transaction_ids(shift: Dict[str, Any]) -> None:
    """Ensure every transaction has an id."""
    for transaction_list in (shift.get("income", []), shift.get("expenses", [])):
        for record in transaction_list:
            if "id" not in record:
                record["id"] = uuid.uuid4().hex


def load_shift(path: Union[str, Path]) -> Dict[str, Any]:
    """Load shift data from a JSON file."""
    path_obj = Path(path)
    with path_obj.open("r", encoding="utf-8") as handle:
        shift = json.load(handle)

    if not isinstance(shift, dict):
        raise ValueError("Shift file is invalid.")
    if "date" not in shift or "income" not in shift or "expenses" not in shift:
        raise ValueError("Shift file is missing required fields.")
    shift["date"] = format_shift_date(shift["date"])
    ensure_transaction_ids(shift)
    return shift


def shift_exists(date: str) -> bool:
    """Return True if a shift file exists for the given date."""
    return get_shift_path(date).exists()


def list_shift_files() -> List[Path]:
    """Return the list of saved shift files."""
    ensure_shift_folder()
    return sorted(DATA_FOLDER.glob("*.json"))
