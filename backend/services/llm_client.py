import os
from functools import lru_cache

from dotenv import load_dotenv
from google import genai
from google.genai import types


# ============================================================
# Fluentify AI - Gemini LLM Client
# ============================================================
# Purpose:
# Central Google Gemini client used by Humanizer and Chat services.
#
# Important:
# Keep GEMINI_API_KEY in backend/.env only.
# Never expose API keys in React/frontend code.
# ============================================================


load_dotenv()


class LLMServiceError(Exception):
    """Custom error for AI service problems."""


@lru_cache(maxsize=1)
def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise LLMServiceError(
            "GEMINI_API_KEY is missing. Please add it to backend/.env."
        )

    return genai.Client(api_key=api_key)


def get_model_name():
    """
    Reads Gemini model name from backend/.env.
    Recommended free-tier friendly model:
    - gemini-2.5-flash
    """

    return os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def _extract_output_text(response):
    """
    Safely extracts text from a Gemini response.
    """

    output_text = getattr(response, "text", None)

    if isinstance(output_text, str) and output_text.strip():
        return output_text.strip()

    # Fallback parser
    candidates = getattr(response, "candidates", None) or []

    texts = []

    for candidate in candidates:
        content = getattr(candidate, "content", None)

        if not content:
            continue

        parts = getattr(content, "parts", None) or []

        for part in parts:
            text = getattr(part, "text", None)

            if isinstance(text, str) and text.strip():
                texts.append(text.strip())

    if texts:
        return "\n".join(texts).strip()

    raise LLMServiceError("The AI model returned an empty response.")


def generate_ai_text(
    instructions,
    user_input,
    max_output_tokens=1200,
    temperature=0.4,
):
    """
    Sends text to Google Gemini and returns generated text.

    This function keeps the same name/signature as your old OpenAI client,
    so humanizer_service.py and chat_service.py do not need big changes.
    """

    try:
        client = get_gemini_client()

        response = client.models.generate_content(
            model=get_model_name(),
            contents=user_input,
            config=types.GenerateContentConfig(
                system_instruction=instructions,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            ),
        )

        return _extract_output_text(response)

    except LLMServiceError:
        raise

    except Exception as error:
        raise LLMServiceError(f"Gemini API error: {str(error)}")