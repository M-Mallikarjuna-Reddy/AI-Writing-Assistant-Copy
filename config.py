"""Application configuration and shared input limits."""

import os

from dotenv import load_dotenv

load_dotenv()

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip() or "gemini-3.8-flash"
MAX_FIELD_LENGTH = 12_000
MAX_TOTAL_INPUT_LENGTH = 24_000
MIN_BLOG_WORD_COUNT = 100
MAX_BLOG_WORD_COUNT = 3_000
