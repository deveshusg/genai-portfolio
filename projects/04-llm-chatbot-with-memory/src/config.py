"""Configuration: reads .env locally and Streamlit secrets when deployed."""

import os

import streamlit as st
from dotenv import load_dotenv

from src.model_manager import DEFAULT_MODEL as MODEL_MANAGER_DEFAULT

load_dotenv()


def get_secret(key, default=None):
    """Return a setting from the environment, then Streamlit secrets, then the default."""
    value = os.getenv(key)
    if value:
        return value
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default


GROQ_API_KEY = get_secret("GROQ_API_KEY")
DEFAULT_MODEL = get_secret("GROQ_MODEL", MODEL_MANAGER_DEFAULT)
TEMPERATURE = float(get_secret("TEMPERATURE", 0.7))
MAX_TOKENS = int(get_secret("MAX_TOKENS", 1000))
MAX_HISTORY_MESSAGES = int(get_secret("MAX_HISTORY_MESSAGES", 10))
SUMMARY_TRIGGER_MESSAGES = int(get_secret("SUMMARY_TRIGGER_MESSAGES", 20))


def _info(parameters, family, model_type, speed):
    return {"parameters": parameters, "family": family, "type": model_type, "speed": speed}


MODEL_INFO = {
    "groq/compound": _info("Compound", "Groq", "Multi-Model System", "Very Fast"),
    "groq/compound-mini": _info("Mini", "Groq", "Multi-Model System", "Very Fast"),
    "openai/gpt-oss-120b": _info("120B", "GPT-OSS", "Open Model", "Fast"),
    "openai/gpt-oss-20b": _info("20B", "GPT-OSS", "Open Model", "Very Fast"),
    "qwen/qwen3-32b": _info("32B", "Qwen", "LLM", "Fast"),
    "meta-llama/llama-4-scout-17b-16e-instruct": _info("17B", "Llama 4", "MoE", "Fast"),
    "llama-3.3-70b-versatile": _info("70B", "Llama 3.3", "LLM", "Fast"),
}
