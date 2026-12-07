from functools import lru_cache
from pathlib import Path

import streamlit as st
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    groq_api_key: str | None = Field(None, validation_alias="GROQ_API_KEY")
    groq_model: str = Field("openai/gpt-oss-120b", validation_alias="GROQ_MODEL")
    groq_timeout_seconds: float = Field(45, validation_alias="GROQ_TIMEOUT_SECONDS")

    gemini_api_key: str | None = Field(None, validation_alias="GEMINI_API_KEY")
    gemini_model: str = Field("gemini-2.5-flash-lite", validation_alias="GEMINI_MODEL")
    gemini_timeout_seconds: float = Field(60, validation_alias="GEMINI_TIMEOUT_SECONDS")
    allow_gemini_free_tier: bool = Field(False, validation_alias="ALLOW_GEMINI_FREE_TIER")

    ollama_base_url: str = Field("http://localhost:11434", validation_alias="OLLAMA_BASE_URL")
    ollama_model: str = Field("llama3.2:3b", validation_alias="OLLAMA_MODEL")
    ollama_timeout_seconds: float = Field(90, validation_alias="OLLAMA_TIMEOUT_SECONDS")
    ollama_fallback_enabled: bool = Field(False, validation_alias="OLLAMA_FALLBACK_ENABLED")

    embedding_model: str = Field("sentence-transformers/all-MiniLM-L6-v2", validation_alias="EMBEDDING_MODEL")
    database_url: str = Field("sqlite:///./data/careerpilot.db", validation_alias="DATABASE_URL")
    faiss_index_path: str = Field("./data/faiss", validation_alias="FAISS_INDEX_PATH")
    upload_dir: str = Field("./data/uploads", validation_alias="UPLOAD_DIR")
    max_upload_mb: int = Field(10, validation_alias="MAX_UPLOAD_MB")
    max_resume_pages: int = Field(20, validation_alias="MAX_RESUME_PAGES")
    max_resume_chars: int = Field(18000, validation_alias="MAX_RESUME_CHARS")
    max_job_description_chars: int = Field(8000, validation_alias="MAX_JOB_DESCRIPTION_CHARS")
    log_level: str = Field("INFO", validation_alias="LOG_LEVEL")

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )

    def ensure_directories(self):
        Path(self.faiss_index_path).mkdir(parents=True, exist_ok=True)
        Path(self.upload_dir).mkdir(parents=True, exist_ok=True)
        if self.database_url.startswith("sqlite:///"):
            Path(self.database_url.removeprefix("sqlite:///")).parent.mkdir(
                parents=True, exist_ok=True
            )


@lru_cache
def get_settings():
    # Streamlit Community Cloud stores app secrets in st.secrets.
    # Pydantic BaseSettings does not read st.secrets automatically, so
    # pass those values explicitly. Local .env / environment settings
    # remain available as fallbacks when a Streamlit secret is absent.
    try:
        streamlit_secrets = dict(st.secrets)
    except Exception:
        streamlit_secrets = {}

    settings = Settings(**streamlit_secrets)
    settings.ensure_directories()
    return settings
