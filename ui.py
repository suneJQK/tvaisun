from hashlib import sha256
from pathlib import Path
from typing import Any, Dict
import streamlit as st
from PIL import Image

from ocr import OCRConfig

def render_sidebar(settings, prompt_error, engine_error, books_error):
    with st.sidebar:
        st.title("☯️ Tử Vi Đẩu Số")
        st.caption("OCR → chuẩn hóa dữ liệu → luận giải Gemini")
        st.divider()
        st.write("Gemini:", "✅ Đã cấu hình" if settings.gemini_api_key else "❌ Thiếu API key")
        st.write("Model:", settings.gemini_model)
        st.write("OCR:", ", ".join(settings.ocr_languages))
        if prompt_error: st.warning(prompt_error)
        if engine_error: st.warning(engine_error)
        if books_error: st.warning(books_error)
        if st.button("🗑️ Xóa phiên", use_container_width=True):
            for key in ("analysis_result", "chat_messages", "ocr_result", "image_signature"):
                st.session_state.pop(key, None)
            st.rerun()

def render_main(settings, repo, ocr, analyzer, system_prompt, engine, books, analysis_error=None):
    st.markdown("<h1 style='text-align:center'>☯️ TỬ VI ĐẨU SỐ — LUẬN GIẢI TỰ ĐỘNG</h1>", unsafe_allow_html=True)
    left, right = st.columns([1, 1.15], gap="large")

    with left:
        st.subheader("📸 Nhập lá số")
        uploaded = st.file_uploader("Ảnh lá số", type=["png","jpg","jpeg","webp"])
        year = st.number_input("Năm luận", 1950, 2100, 2026)
        note = st.text_area("Yêu cầu thêm", "Ưu tiên tính cách, công việc, tài chính, tình cảm và diễn biến năm; chỉ kết luận khi có căn cứ.")
        with st.expander("⚙️ Căn chỉnh OCR"):
            cfg = OCRConfig(
                top_cut=st.slider("Lề trên (%)", 0, 25, 0),
                bottom_cut=st.slider("Lề dưới (%)", 0, 25, 3),
                side_cut=st.slider("Lề hai bên (%)", 0, 15, 0),
                overlap_px=st.slider("Overlap (px)", 0, 60, 15),
            )

        if uploaded:
            raw = uploaded.getvalue()
            signature = sha256(raw).hexdigest()
            image = Image.open(uploaded).convert("RGB")
            st.image(image, caption=uploaded.name, use_container_width=True)

            if st.session_state.get("image_signature") != signature:
                st.session_state.image_signature = signature
                st.session_state.analysis_result = ""
                st.session_state.ocr_result = {}

            if st.button("🔎 Quét 12 cung", type="secondary", use_container_width=True):
                with st.spinner("Đang cắt ảnh và OCR..."):
                    crops = ocr.crop_12_cung(image, cfg)
                    st.session_state.ocr_result = ocr.extract(crops)
                st.success("Đã OCR xong 12 cung.")

            if st.session_state.get("ocr_result"):
                with st.expander("🧾 Dữ liệu OCR", expanded=False):
                    st.json(st.session_state.ocr_result)

            if st.button("🧠 Luận giải", type="primary", use_container_width=True):
                if not analyzer:
                    st.error("Chưa cấu hình GEMINI_API_KEY.")
                elif not st.session_state.get("ocr_result"):
                    st.warning("Hãy OCR lá số trước.")
                else:
                    with st.spinner("Gemini đang luận giải..."):
                        try:
                            st.session_state.analysis_result = analyzer.analyze(
                                st.session_state.ocr_result, system_prompt, engine, books, int(year), note
                            )
                            st.session_state.chat_messages = []
                        except Exception as exc:
                            st.error(f"Lỗi luận giải: {exc}")

    with right:
        st.subheader("📜 Kết quả")
        if analysis_error:
            st.info("Có cảnh báo dữ liệu ở sidebar; ứng dụng vẫn có thể chạy nếu các file còn lại hợp lệ.")
        result = st.session_state.get("analysis_result", "")
        if result:
            st.markdown(result)
            st.download_button(
                "⬇️ Tải bài luận (.md)",
                result,
                file_name="tu_vi_luan_giai.md",
                mime="text/markdown",
                use_container_width=True,
            )
        else:
            st.info("Chưa có bài luận giải.")

        st.divider()
        st.subheader("💬 Hỏi tiếp")
        question = st.chat_input("Ví dụ: Năm nay công việc nên chú ý điều gì?")
        if question:
            if not analyzer:
                st.error("Chưa cấu hình GEMINI_API_KEY.")
            elif not result:
                st.warning("Hãy tạo bài luận giải trước.")
            else:
                st.session_state.chat_messages.append({"role":"user","content":question})
                try:
                    answer = analyzer.chat(
                        question, result, st.session_state.get("ocr_result", {}),
                        engine, int(year), st.session_state.chat_messages
                    )
                    st.session_state.chat_messages.append({"role":"assistant","content":answer})
                except Exception as exc:
                    st.error(f"Lỗi chat: {exc}")

        for message in st.session_state.get("chat_messages", []):
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
