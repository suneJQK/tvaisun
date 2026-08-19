import json
from typing import Any, Dict, List

from google import genai
from google.genai import types

class GeminiAnalyzer:
    def __init__(self, api_key: str, model: str = "gemini-3.6-flash"):
        if not api_key:
            raise ValueError("Thiếu GEMINI_API_KEY.")
        self.client = genai.Client(api_key=api_key)
        self.model = model

    @staticmethod
    def _trim(value: Any, limit: int) -> str:
        text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2)
        return text if len(text) <= limit else text[:limit] + "\n...[TRUNCATED]..."

    def _generate(self, prompt: str, max_output_tokens: int = 24000) -> str:
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=max_output_tokens,
            ),
        )
        text = getattr(response, "text", None)
        if not text:
            raise RuntimeError("Gemini không trả về nội dung.")
        return text.strip()

    def analyze(self, ocr_data: Dict[str, List[str]], system_prompt: str,
                engine: Dict[str, Any], books: Any, year: int, note: str) -> str:
        prompt = f"""
Bạn là hệ thống hỗ trợ luận giải Tử Vi Đẩu Số. Đây là công cụ tham khảo, không phải kết luận khoa học hay tư vấn y tế/pháp lý/tài chính.

MỤC TIÊU
- Chỉ suy luận từ dữ liệu OCR và bộ quy tắc được cung cấp.
- Không tự bịa vị trí sao/cung khi OCR thiếu.
- Không kết luận từ một sao đơn lẻ.
- Phân biệt bản cung, tam hợp, xung chiếu, nhị hợp, giáp cung, Tuần/Triệt và các tầng hạn.
- Mọi câu trích sách phải có trong dữ liệu BOOKS; nếu không có, nói rõ không tìm thấy nguồn.

NĂM: {year}
GHI CHÚ: {note}

OCR:
{self._trim(ocr_data, 100000)}

ENGINE:
{self._trim(engine, 100000)}

BOOKS:
{self._trim(books, 50000)}

SYSTEM PROMPT:
{self._trim(system_prompt, 50000)}

ĐẦU RA
1. Kiểm tra dữ liệu và nêu phần thiếu.
2. Mệnh/Thân và tổng quan.
3. Phân tích 12 cung theo cùng một khuôn mẫu.
4. Tam phương Tứ chính và các trục Mệnh-Tài-Quan.
5. Đại vận, Tiểu hạn, Lưu niên nếu dữ liệu đủ.
6. Cơ hội, rủi ro, khuyến nghị.
7. Bảng tóm tắt điểm 0-10 chỉ khi đủ căn cứ.
8. Độ tin cậy và các điểm cần người dùng kiểm tra lại.

Không trình bày suy nghĩ nội bộ. Chỉ đưa ra kết luận, căn cứ và mức độ tin cậy.
"""
        return self._generate(prompt)

    def chat(self, question: str, analysis: str, ocr_data: Dict[str, List[str]],
             engine: Dict[str, Any], year: int, history: List[Dict[str, str]]) -> str:
        history_text = "\n".join(
            f"{m.get('role','user').upper()}: {m.get('content','')}" for m in history[-10:]
        )
        prompt = f"""
Bạn đang tiếp tục trao đổi về một lá số Tử Vi đã được OCR và phân tích.
Năm đang xét: {year}

BÀI PHÂN TÍCH:
{self._trim(analysis, 90000)}

OCR:
{self._trim(ocr_data, 50000)}

ENGINE:
{self._trim(engine, 50000)}

LỊCH SỬ:
{history_text}

CÂU HỎI:
{question}

Trả lời trực tiếp bằng tiếng Việt. Nếu dữ liệu không đủ, nói rõ thiếu gì.
Không bịa sao, cung, ngày tháng hoặc nguồn sách.
"""
        return self._generate(prompt, max_output_tokens=10000)
