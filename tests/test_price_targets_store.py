from bot import handle_command
from price_targets import load_targets, remove_target, save_targets, upsert_target


def test_load_targets_missing_file(tmp_path):
    assert load_targets(tmp_path / "missing.csv") == {}


def test_save_and_load_targets(tmp_path):
    path = tmp_path / "price_targets.csv"
    save_targets({"UUUU": 12.5, "UEC": 5.0}, path)
    assert load_targets(path) == {"UEC": 5.0, "UUUU": 12.5}


def test_upsert_target_creates_and_updates(tmp_path):
    path = tmp_path / "price_targets.csv"
    upsert_target("uuuu", 10, path)
    assert load_targets(path) == {"UUUU": 10.0}
    upsert_target("UUUU", 11.5, path)
    assert load_targets(path) == {"UUUU": 11.5}


def test_remove_target(tmp_path):
    path = tmp_path / "price_targets.csv"
    upsert_target("UUUU", 10, path)
    remove_target("UUUU", path)
    assert load_targets(path) == {}


def test_remove_target_missing_is_noop(tmp_path):
    path = tmp_path / "price_targets.csv"
    remove_target("UUUU", path)
    assert load_targets(path) == {}


def test_handle_command_set_and_get(tmp_path):
    path = tmp_path / "price_targets.csv"
    reply, updated = handle_command("/pt UUUU 12.5", str(path))
    assert updated is True
    assert "UUUU" in reply and "12.50" in reply

    reply, updated = handle_command("/pt UUUU", str(path))
    assert updated is False
    assert "12.50" in reply


def test_handle_command_list(tmp_path):
    path = tmp_path / "price_targets.csv"
    upsert_target("UUUU", 12.5, path)
    upsert_target("UEC", 5.0, path)
    reply, _ = handle_command("/ptlist", str(path))
    assert "UUUU: $12.50" in reply
    assert "UEC: $5.00" in reply


def test_handle_command_clear(tmp_path):
    path = tmp_path / "price_targets.csv"
    upsert_target("UUUU", 12.5, path)
    reply, updated = handle_command("/ptclear UUUU", str(path))
    assert updated is True
    assert load_targets(path) == {}


def test_handle_command_invalid_price(tmp_path):
    path = tmp_path / "price_targets.csv"
    reply, updated = handle_command("/pt UUUU nope", str(path))
    assert updated is False
    assert "Invalid price" in reply


def test_handle_command_usage(tmp_path):
    path = tmp_path / "price_targets.csv"
    reply, updated = handle_command("/pt", str(path))
    assert updated is False
    assert "Usage" in reply
