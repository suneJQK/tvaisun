import json
from pathlib import Path
import ast

ROOT = Path(__file__).resolve().parent
required = ["app.py","config.py","data_loader.py","ocr.py","ai_engine.py","ui.py",
            "tu_vi_engine.json","books_cache.json","requirements.txt"]
for name in required:
    assert (ROOT / name).exists(), f"Missing {name}"

for name in ["app.py","config.py","data_loader.py","ocr.py","ai_engine.py","ui.py"]:
    ast.parse((ROOT / name).read_text(encoding="utf-8"))

for name in ["tu_vi_engine.json","books_cache.json"]:
    json.loads((ROOT / name).read_text(encoding="utf-8"))

print("Repository validation: OK")
