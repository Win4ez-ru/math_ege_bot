import json

from database.db_manager import Database


def test_database_persists_user_data(tmp_path):
    path = tmp_path / "database.json"
    database = Database(path)

    database.save_user(42, {"first_name": "Example"})

    reloaded = Database(path)
    assert reloaded.get_user(42) == {"first_name": "Example"}


def test_database_save_produces_valid_json(tmp_path):
    path = tmp_path / "database.json"
    database = Database(path)
    database.init_sections()

    with path.open(encoding="utf-8") as file:
        stored = json.load(file)

    assert "ege_profile" in stored["sections"]
    assert not path.with_suffix(".json.tmp").exists()
