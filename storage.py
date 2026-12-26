import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

FILES = {
    "laboratories": DATA_DIR / "laboratories.json",
    "equipment": DATA_DIR / "equipment.json",
    "users": DATA_DIR / "users.json",
    "sessions": DATA_DIR / "sessions.json",
    "maintenance": DATA_DIR / "maintenance.json",
}


def initialize_storage():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    for file_path in FILES.values():
        if not file_path.exists():
            file_path.write_text("[]", encoding="utf-8")


def load_data(collection):
    if collection not in FILES:
        raise ValueError("Invalid data collection.")

    initialize_storage()

    with FILES[collection].open("r", encoding="utf-8") as file:
        try:
            data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid JSON data in {FILES[collection].name}."
            ) from error

    if not isinstance(data, list):
        raise ValueError(
            f"{FILES[collection].name} must contain a JSON list."
        )

    return data


def save_data(collection, data):
    if collection not in FILES:
        raise ValueError("Invalid data collection.")

    initialize_storage()

    file_path = FILES[collection]
    temporary_path = file_path.with_suffix(".tmp")

    with temporary_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    temporary_path.replace(file_path)
