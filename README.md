# Tử Vi Đẩu Số — bản đã làm sạch

Bản này tái cấu trúc ứng dụng thành các module nhỏ hơn:

- `app.py`: entry point Streamlit.
- `config.py`: secrets và cấu hình.
- `ocr.py`: cắt 12 cung + tiền xử lý + EasyOCR.
- `data_loader.py`: nạp engine, prompt và kho tham khảo.
- `ai_engine.py`: Gemini API và chat.
- `ui.py`: giao diện.
- `tu_vi_engine.json`: engine quy tắc dạng JSON hợp lệ.
- `books_cache.json`: kho tham khảo theo schema, không nhúng tài liệu có bản quyền.
- `tests/`: kiểm thử cơ bản.

## Chạy local

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Tạo `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "YOUR_KEY"
GEMINI_MODEL = "gemini-3.6-flash"
OCR_GPU = "false"
```

Không commit API key hoặc ảnh lá số riêng tư vào Git.

## Luồng xử lý

Ảnh → cắt 12 cung → EasyOCR → JSON OCR → Gemini + engine → bài luận → chat tiếp.

## Lưu ý

Đây là phần mềm tham khảo theo hệ thống Tử Vi, không phải công cụ khoa học để dự đoán chắc chắn tương lai.
