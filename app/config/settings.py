"""Central configuration. Values come from environment variables / .env (prefix FINPULSE_)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="FINPULSE_",
        env_file=".env",
        extra="ignore",
    )

    app_name: str = "FinPulse"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False
    host: str = "127.0.0.1"
    port: int = 8000
    # SQLite only for now (simple architecture, no extra infrastructure).
    database_url: str = "sqlite:///data/finpulse.db"
    # Uploaded PDFs are stored under <data_dir>/raw/.
    data_dir: str = "data"
    max_upload_mb: int = 25
    # Semantic retrieval. Downloaded from Hugging Face on first use, then cached locally.
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    # Financial NLP. Domain-adapted FinBERT for sentiment evidence.
    finbert_model: str = "ProsusAI/finbert"
    # Optional Gemini LLM integration (supports both Gemini Developer API and Vertex AI Express keys).
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    # Optional Market Data & Financial News API keys for the bottom live ticker bar.
    finnhub_api_key: str = ""
    alpha_vantage_api_key: str = ""
    news_api_key: str = ""
    ticker_cache_ttl_seconds: int = 120


@lru_cache
def get_settings() -> Settings:
    return Settings()
