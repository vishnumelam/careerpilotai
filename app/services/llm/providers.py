from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama

from app.core.config import get_settings
from app.core.exceptions import LLMProviderError


def chain(llm, schema, method=None):
    prompt = ChatPromptTemplate.from_messages(
        [("system", "{system}"), ("human", "{user}")]
    )
    kwargs = {"method": method} if method else {}
    return prompt | llm.with_structured_output(schema, **kwargs)


def groq(system, user, schema):
    settings = get_settings()
    if not settings.groq_api_key:
        raise LLMProviderError("GROQ_API_KEY is not configured.")
    try:
        llm = ChatGroq(
            model=settings.groq_model,
            api_key=settings.groq_api_key,
            temperature=0,
            timeout=settings.groq_timeout_seconds,
            max_retries=1,
            max_tokens=3072,
        )
        return chain(llm, schema, method="json_schema").invoke(
            {"system": system, "user": user}
        )
    except Exception as exc:
        raise LLMProviderError(
            f"Groq failed: {type(exc).__name__}: {exc}"
        ) from exc


def gemini(system, user, schema):
    settings = get_settings()
    if not settings.gemini_api_key:
        raise LLMProviderError("GEMINI_API_KEY is not configured.")
    try:
        llm = ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            google_api_key=settings.gemini_api_key,
            temperature=0,
            timeout=settings.gemini_timeout_seconds,
            max_retries=1,
            max_output_tokens=4096,
        )
        return chain(llm, schema, method="json_schema").invoke(
            {"system": system, "user": user}
        )
    except Exception as exc:
        raise LLMProviderError(
            f"Gemini failed: {type(exc).__name__}: {exc}"
        ) from exc


def ollama(system, user, schema):
    settings = get_settings()
    try:
        llm = ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=0,
            timeout=settings.ollama_timeout_seconds,
        )
        return chain(llm, schema).invoke({"system": system, "user": user})
    except Exception as exc:
        raise LLMProviderError(
            f"Ollama failed: {type(exc).__name__}: {exc}"
        ) from exc


def generate(system, user, schema):
    """Try Groq, then optional Gemini, then optional local Ollama.

    Gemini's free tier may use submitted content to improve Google's products.
    It is therefore disabled unless the app owner explicitly opts in via
    ALLOW_GEMINI_FREE_TIER=true in Streamlit Secrets.
    """
    settings = get_settings()
    errors = []

    if settings.groq_api_key:
        try:
            return groq(system, user, schema), "Groq", False, None
        except LLMProviderError as exc:
            errors.append(str(exc))

    if settings.gemini_api_key and settings.allow_gemini_free_tier:
        try:
            result = gemini(system, user, schema)
            reason = "; ".join(errors) if errors else None
            return result, "Gemini", bool(errors), reason
        except LLMProviderError as exc:
            errors.append(str(exc))

    if settings.ollama_fallback_enabled:
        try:
            result = ollama(system, user, schema)
            reason = "; ".join(errors) if errors else None
            return result, "Ollama", bool(errors), reason
        except LLMProviderError as exc:
            errors.append(str(exc))

    if not errors:
        if settings.gemini_api_key and not settings.allow_gemini_free_tier:
            raise LLMProviderError(
                "Gemini backup is configured but disabled. Set "
                "ALLOW_GEMINI_FREE_TIER=true only if you accept Google's "
                "free-tier data-use terms for submitted resume content."
            )
        raise LLMProviderError(
            "No AI provider configured. Add GROQ_API_KEY or configure an "
            "eligible backup provider."
        )
    raise LLMProviderError(" | ".join(errors))
