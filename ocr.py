from dataclasses import dataclass
from typing import Dict, List, Tuple
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

GRID_MAP = {
    "Hợi": (3, 3), "Tý": (2, 3), "Sửu": (1, 3), "Dần": (0, 3),
    "Mão": (0, 2), "Thìn": (0, 1), "Tị": (0, 0), "Ngọ": (1, 0),
    "Mùi": (2, 0), "Thân": (3, 0), "Dậu": (3, 1), "Tuất": (3, 2),
}

@dataclass
class OCRConfig:
    top_cut: float = 0
    bottom_cut: float = 3
    side_cut: float = 0
    overlap_px: int = 15

class OCRProcessor:
    def __init__(self, languages=("vi", "en"), gpu=False, model_dir=""):
        try:
            import easyocr
        except ImportError as exc:
            raise RuntimeError("Chưa cài EasyOCR. Hãy chạy pip install -r requirements.txt") from exc
        kwargs = {"gpu": gpu}
        if model_dir:
            kwargs["model_storage_directory"] = model_dir
        self.reader = easyocr.Reader(list(languages), **kwargs)

    @staticmethod
    def crop_12_cung(image: Image.Image, cfg: OCRConfig = OCRConfig()) -> Dict[str, Image.Image]:
        if image is None:
            return {}
        width, height = image.size
        left = width * cfg.side_cut / 100
        right = width * (1 - cfg.side_cut / 100)
        top = height * cfg.top_cut / 100
        bottom = height * (1 - cfg.bottom_cut / 100)
        step_x = max(1, (right - left) / 4)
        step_y = max(1, (bottom - top) / 4)
        result = {}
        for name, (col, row) in GRID_MAP.items():
            x1 = max(0, int(left + col * step_x - cfg.overlap_px))
            y1 = max(0, int(top + row * step_y - cfg.overlap_px))
            x2 = min(width, int(left + (col + 1) * step_x + cfg.overlap_px))
            y2 = min(height, int(top + (row + 1) * step_y + cfg.overlap_px))
            if x2 > x1 and y2 > y1:
                result[name] = image.crop((x1, y1, x2, y2))
        return result

    @staticmethod
    def preprocess(image: Image.Image) -> Image.Image:
        image = image.convert("RGB")
        image = image.resize((image.width * 2, image.height * 2))
        image = ImageEnhance.Contrast(image).enhance(1.35)
        image = ImageEnhance.Sharpness(image).enhance(1.25)
        return image.filter(ImageFilter.SHARPEN)

    def extract(self, crops: Dict[str, Image.Image]) -> Dict[str, List[str]]:
        output = {}
        for name, crop in crops.items():
            prepared = self.preprocess(crop)
            try:
                text = self.reader.readtext(np.asarray(prepared), detail=0, paragraph=False)
            except Exception as exc:
                text = [f"[OCR_ERROR] {exc}"]
            output[name] = [str(x).strip() for x in text if str(x).strip()]
        return output
