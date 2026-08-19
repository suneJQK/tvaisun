from dataclasses import dataclass
import os
from pathlib import Path
from typing import Tuple

try:
    import streamlit as st
except Exception:
    st = None

def get_secret(name: str, default: str = "") -> str:
    """Read Streamlit secrets first, then environment variables."""
    if st is not None:
        try:
            value = st.secrets.get(name)
            if value not in (None, ""):
                return str(value)
        except Exception:
            pass
    return str(os.getenv(name, default) or "")

@dataclass(frozen=True)
class Settings:
    base_dir: Path
    gemini_api_key: str
    gemini_model: str
    ocr_languages: Tuple[str, ...]
    ocr_gpu: bool
    ocr_model_dir: str
    max_prompt_chars: int
    max_books_chars: int

    @classmethod
    def from_environment(cls, base_dir: Path) -> "Settings":
        langs = tuple(x.strip() for x in get_secret("OCR_LANGUAGES", "vi,en").split(",") if x.strip())
        return cls(
            base_dir=base_dir,
            gemini_api_key=get_secret("GEMINI_API_KEY"),
            gemini_model=get_secret("GEMINI_MODEL", "gemini-3.6-flash"),
            ocr_languages=langs or ("vi", "en"),
            ocr_gpu=get_secret("OCR_GPU", "false").lower() in {"1", "true", "yes", "on"},
            ocr_model_dir=get_secret("OCR_MODEL_DIR", ""),
            max_prompt_chars=int(get_secret("MAX_PROMPT_CHARS", "120000")),
            max_books_chars=int(get_secret("MAX_BOOKS_CHARS", "60000")),
        )
