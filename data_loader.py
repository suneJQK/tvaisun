from pathlib import Path
import json
from typing import Any, Optional, Tuple

class DataRepository:
    def __init__(self, base_dir: Path):
        self.base_dir = Path(base_dir)
        self.prompt_dir = self.base_dir / "system_prompts"

    @staticmethod
    def _compact(value: Any, max_chars: int) -> str:
        if isinstance(value, str):
            text = value
        else:
            text = json.dumps(value, ensure_ascii=False, indent=2)
        return text if len(text) <= max_chars else text[:max_chars] + "\n...[TRUNCATED]..."

    def load_json(self, filename: str) -> Tuple[Optional[Any], Optional[str]]:
        path = self.base_dir / filename
        if not path.exists():
            return None, f"Thiếu {filename}"
        try:
            with path.open("r", encoding="utf-8") as f:
                return json.load(f), None
        except json.JSONDecodeError as exc:
            return None, f"{filename} không hợp lệ: {exc}"
        except OSError as exc:
            return None, f"Không đọc được {filename}: {exc}"

    def load_system_prompt(self) -> Tuple[str, Optional[str]]:
        if not self.prompt_dir.exists():
            return "", "Thiếu thư mục system_prompts"
        parts = []
        for path in sorted(self.prompt_dir.glob("*.txt"), key=lambda p: p.name.lower()):
            try:
                text = path.read_text(encoding="utf-8").strip()
            except OSError as exc:
                return "", f"Lỗi đọc {path.name}: {exc}"
            if text:
                parts.append(f"===== {path.name} =====\n{text}")
        if not parts:
            return "", "system_prompts chưa có nội dung"
        return "\n\n".join(parts), None
