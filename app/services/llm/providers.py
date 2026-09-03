from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama

from app.core.config import get_settings
from app.core.exceptions import LLMProviderError


def chain(llm, schema, method=None):
    """
    Build a LangChain prompt + structured-output chain.

    For Groq, we can use native JSON Schema structured output.
    For Ollama, we keep LangChain's default structured-output behavior.
    """
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "{system}"),
            ("human", "{user}"),
        ]
    )

    structured_kwargs = {}

    if method is not None:
        structured_kwargs["method"] = method

    structured_llm = llm.with_structured_output(
        schema,
        **structured_kwargs,
    )

    return prompt | structured_llm


def groq(system, user, schema):
    """
    Generate a structured response using Groq.

    Groq's GPT-OSS models support native JSON Schema structured outputs.
    Using JSON Schema mode avoids relying on tool/function calling for
    normal structured extraction tasks.
    """
    settings = get_settings()

    if not settings.groq_api_key:
        raise LLMProviderError(
            "GROQ_API_KEY is not configured."
        )

    try:
        llm = ChatGroq(
            model=settings.groq_model,
            api_key=settings.groq_api_key,
            temperature=0,
            timeout=settings.groq_timeout_seconds,
            max_retries=1,
        )

        structured_chain = chain(
            llm,
            schema,
            method="json_schema",
        )

        return structured_chain.invoke(
            {
                "system": system,
                "user": user,
            }
        )

    except Exception as exc:
        raise LLMProviderError(
            f"Groq failed: {type(exc).__name__}: {exc}"
        ) from exc


def ollama(system, user, schema):
    """
    Generate a structured response using local Ollama.

    Ollama remains the fallback provider when Groq is unavailable.
    """
    settings = get_settings()

    try:
        llm = ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=0,
            timeout=settings.ollama_timeout_seconds,
        )

        structured_chain = chain(
            llm,
            schema,
        )

        return structured_chain.invoke(
            {
                "system": system,
                "user": user,
            }
        )

    except Exception as exc:
        raise LLMProviderError(
            f"Ollama failed: {type(exc).__name__}: {exc}"
        ) from exc


def generate(system, user, schema):
    """
    Primary LLM generation function.

    Strategy:

    1. Try Groq first.
    2. If Groq fails, automatically fall back to Ollama.
    3. Preserve information about which provider was used.
    4. Preserve the original Groq failure reason for debugging.
    """
    settings = get_settings()

    groq_error = None

    if settings.groq_api_key:
        try:
            result = groq(
                system,
                user,
                schema,
            )

            return (
                result,
                "Groq",
                False,
                None,
            )

        except LLMProviderError as exc:
            groq_error = str(exc)

    try:
        result = ollama(
            system,
            user,
            schema,
        )

        return (
            result,
            "Ollama",
            bool(settings.groq_api_key),
            groq_error,
        )

    except LLMProviderError as ollama_error:
        if groq_error:
            raise LLMProviderError(
                f"Groq failed: {groq_error}; "
                f"Ollama failed: {ollama_error}"
            ) from ollama_error

        raise