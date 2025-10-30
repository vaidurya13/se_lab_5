"""
inventory_system.py

Simple inventory management utilities with safe file handling and logging.
"""

import json
import logging
from datetime import datetime
from typing import Dict, List

# Configure logging
logging.basicConfig(
    filename="inventory.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

DEFAULT_INVENTORY_FILE = "inventory.json"


def add_item(
    inventory: Dict[str, int],
    item: str,
    qty: int,
    logs: List[str] = None,
) -> None:
    """Add quantity of an item to the inventory."""
    if logs is None:
        logs = []

    if not isinstance(item, str) or not isinstance(qty, int):
        logging.warning(
            "Invalid input types for add_item: item=%r, qty=%r",
            item,
            qty,
        )
        return

    if qty < 0:
        logging.warning("Negative quantity not allowed for item: %s", item)
        return

    inventory[item] = inventory.get(item, 0) + qty
    message = f"{datetime.now()}: Added {qty} of {item}"
    logs.append(message)
    logging.info("Added %d of %s", qty, item)


def remove_item(inventory: Dict[str, int], item: str, qty: int) -> None:
    """Remove quantity of an item from the inventory."""
    if not isinstance(item, str) or not isinstance(qty, int):
        logging.warning(
            "Invalid input types for remove_item: item=%r, qty=%r",
            item,
            qty,
        )
        return

    if qty < 0:
        logging.warning(
            "Negative quantity not allowed for remove operation: %s",
            item,
        )
        return

    try:
        current = inventory[item]
    except KeyError:
        logging.warning("Attempted to remove non-existent item: %s", item)
        return

    if qty >= current:
        del inventory[item]
        logging.info(
            "Removed item %s from inventory (qty removed: %d)",
            item,
            qty,
        )
    else:
        inventory[item] = current - qty
        logging.info("Removed %d of %s", qty, item)


def get_qty(inventory: Dict[str, int], item: str) -> int:
    """Return the current quantity of an item (0 if missing)."""
    return inventory.get(item, 0)


def load_data(file_path: str = DEFAULT_INVENTORY_FILE) -> Dict[str, int]:
    """Load inventory data from a JSON file."""
    try:
        with open(file_path, "r", encoding="utf-8") as file_handle:
            data = json.load(file_handle)
            if isinstance(data, dict):
                return {str(k): int(v) for k, v in data.items()}
            logging.warning(
                "Inventory file %s did not contain a dict; starting empty.",
                file_path,
            )
            return {}
    except FileNotFoundError:
        logging.warning(
            "File %s not found. Starting with empty inventory.",
            file_path,
        )
        return {}
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        logging.warning(
            "Error reading inventory file %s: %s. Starting empty.",
            file_path,
            exc,
        )
        return {}


def save_data(
    inventory: Dict[str, int],
    file_path: str = DEFAULT_INVENTORY_FILE,
) -> None:
    """Save inventory data to a JSON file."""
    with open(
        file_path,
        "w",
        encoding="utf-8",
    ) as file_handle:
        json.dump(
            inventory,
            file_handle,
            indent=4,
        )


def print_data(inventory: Dict[str, int]) -> None:
    """Print inventory items and quantities to stdout."""
    print("Items Report")
    for item_name, quantity in inventory.items():
        print(f"{item_name} -> {quantity}")


def check_low_items(
    inventory: Dict[str, int],
    threshold: int = 5,
) -> List[str]:
    """Return list of items with quantity below threshold."""
    return [item for item, qty in inventory.items() if qty < threshold]


def main() -> None:
    """Sample main function demonstrating inventory operations."""
    inventory: Dict[str, int] = {}
    logs: List[str] = []

    add_item(inventory, "apple", 10, logs)
    add_item(inventory, "banana", 2, logs)
    remove_item(inventory, "apple", 3)
    remove_item(inventory, "orange", 1)

    print(
        "Apple stock:",
        get_qty(
            inventory,
            "apple",
        ),
    )
    print(
        "Low items:",
        check_low_items(
            inventory,
        ),
    )

    save_data(inventory)
    loaded_inventory = load_data()
    print_data(loaded_inventory)


if __name__ == "__main__":
    main()
