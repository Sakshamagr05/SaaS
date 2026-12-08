
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from groq import (
    APIConnectionError,
    APIStatusError,
    AuthenticationError,
    RateLimitError,
)


ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(ENV_PATH)


def get_llm():

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing")

    if not model:
        raise ValueError("GROQ_MODEL is missing")

    return ChatGroq(
        model=model,
        temperature=0,
        api_key=api_key,
        max_retries=2,
        timeout=30
    )


def invoke_llm(prompt: str):

    try:
        llm = get_llm()
        return llm.invoke(prompt)

    except AuthenticationError as exc:
        raise RuntimeError(
            "Groq authentication failed. Check your API key."
        ) from exc

    except RateLimitError as exc:
        raise RuntimeError(
            "Groq API rate limit reached. Try again later."
        ) from exc

    except APIConnectionError as exc:
        raise RuntimeError(
            "Unable to connect to Groq API."
        ) from exc

    except APIStatusError as exc:
        raise RuntimeError(
            f"Groq API returned an error: {exc.status_code}"
        ) from exc
