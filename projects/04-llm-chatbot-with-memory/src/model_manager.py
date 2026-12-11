"""The Groq-hosted models the user can pick from."""

AVAILABLE_MODELS = [
    "groq/compound",
    "groq/compound-mini",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "qwen/qwen3-32b",
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "llama-3.3-70b-versatile",
]

DEFAULT_MODEL = "groq/compound"


def initialize_model_state(session_state):
    if "selected_model" not in session_state:
        session_state["selected_model"] = DEFAULT_MODEL


def get_sorted_models(session_state):
    return AVAILABLE_MODELS


def clean_model_name(model_name):
    if model_name is None:
        return None
    return str(model_name).strip()
