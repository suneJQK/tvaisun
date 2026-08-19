#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Streamlit entry point for Tử Vi luận giải."""

from pathlib import Path
import streamlit as st

from config import Settings
from data_loader import DataRepository
from ocr import OCRProcessor
from ai_engine import GeminiAnalyzer
from ui import render_sidebar, render_main

BASE_DIR = Path(__file__).resolve().parent
settings = Settings.from_environment(BASE_DIR)

st.set_page_config(
    page_title="Tử Vi Đẩu Số — Luận Giải",
    page_icon="☯️",
    layout="wide",
    initial_sidebar_state="expanded",
)

@st.cache_resource(show_spinner=False)
def get_ocr():
    return OCRProcessor(
        languages=settings.ocr_languages,
        gpu=settings.ocr_gpu,
        model_dir=settings.ocr_model_dir,
    )

@st.cache_resource(show_spinner=False)
def get_analyzer(api_key: str, model: str):
    return GeminiAnalyzer(api_key=api_key, model=model)

repo = DataRepository(BASE_DIR)
system_prompt, prompt_error = repo.load_system_prompt()
engine, engine_error = repo.load_json("tu_vi_engine.json")
books, books_error = repo.load_json("books_cache.json")

render_sidebar(settings, prompt_error, engine_error, books_error)

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = ""
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []
if "ocr_result" not in st.session_state:
    st.session_state.ocr_result = {}
if "image_signature" not in st.session_state:
    st.session_state.image_signature = ""

ocr = get_ocr()
analyzer = get_analyzer(settings.gemini_api_key, settings.gemini_model) if settings.gemini_api_key else None

render_main(
    settings=settings,
    repo=repo,
    ocr=ocr,
    analyzer=analyzer,
    system_prompt=system_prompt,
    engine=engine or {},
    books=books or {},
    analysis_error=prompt_error or engine_error or books_error,
)
