import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("LLM_API_KEY")
BASE_URL = os.getenv("LLM_BASE_URL")
LLM_MODEL = os.getenv("LLM_MODEL")
MAX_INPUT_LENGTH = int(os.getenv("MAX_INPUT_LENGTH", 300))


class ValidationError(Exception):
    pass


class APIAccessError(Exception):
    pass


class APIServiceError(Exception):
    pass


class APITimeoutError(Exception):
    pass


class APIEmptyResponseError(Exception):
    pass


def validate_input(dish: str) -> None:
    if not dish or not dish.strip():
        raise ValidationError(
            "Напишите, что хотите приготовить."
        )

    if len(dish) > MAX_INPUT_LENGTH:
        raise ValidationError(
            "Слишком длинный текст — сократите или разбейте на части."
        )


def build_prompt(dish: str, people: str, output_format: str) -> str:
    base = f"""
Ты — помощник по готовке.

Блюдо: {dish}
Количество человек: {people}

Верни:
1. Список продуктов
2. Количество ингредиентов

Формат:
- один продукт на строку
"""

    if output_format == "Список + шаги":
        base += """
3. Добавь 5-8 коротких шагов приготовления.
"""

    return base.strip()


def generate_shopping_list(dish: str, people: str, output_format: str) -> str:

    validate_input(dish)

    if not API_KEY:
        raise APIAccessError(
            "Не настроен доступ к сервису."
        )

    prompt = build_prompt(
        dish=dish,
        people=people,
        output_format=output_format
    )

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": LLM_MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.3
    }

    try:
        response = requests.post(
            BASE_URL,
            headers=headers,
            json=payload,
            timeout=20
        )

    except requests.Timeout:
        raise APITimeoutError(
            "Не удалось получить ответ. Попробуйте ещё раз."
        )

    except requests.RequestException:
        raise APITimeoutError(
            "Не удалось получить ответ. Попробуйте ещё раз."
        )

    if response.status_code in (401, 403):
        raise APIAccessError(
            "Не настроен доступ к сервису."
        )

    if response.status_code >= 500:
        raise APIServiceError(
            "Сервис временно недоступен. Попробуйте позже."
        )

    data = response.json()

    try:
        content = (
            data["choices"][0]["message"]["content"]
        )

    except (KeyError, IndexError, TypeError):
        raise APIEmptyResponseError(
            "Пустой ответ модели. Попробуйте переформулировать вопрос."
        )

    if not content.strip():
        raise APIEmptyResponseError(
            "Пустой ответ модели. Попробуйте переформулировать вопрос."
        )

    return content