from openai import OpenAI
from src.config import API_KEY, BASE_URL, MAX_TOKENS, MODEL_NAME, TEMPERATURE

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY
)


def ask_llm(messages):

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS
    )

    return response.choices[0].message.content
