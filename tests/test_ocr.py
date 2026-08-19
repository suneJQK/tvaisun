from PIL import Image
from ocr import OCRProcessor, GRID_MAP, OCRConfig

def test_grid_has_12_palaces():
    assert len(GRID_MAP) == 12

def test_crop_12_cung_geometry():
    image = Image.new("RGB", (1600, 1600), "white")
    crops = OCRProcessor.crop_12_cung(image, OCRConfig())
    assert set(crops) == set(GRID_MAP)
    assert all(c.width > 0 and c.height > 0 for c in crops.values())
