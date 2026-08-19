import json
from data_loader import DataRepository

def test_load_json(tmp_path):
    (tmp_path / "x.json").write_text(json.dumps({"ok": True}), encoding="utf-8")
    data, err = DataRepository(tmp_path).load_json("x.json")
    assert err is None
    assert data["ok"] is True
