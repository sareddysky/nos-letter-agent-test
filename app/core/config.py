"""
Centralized app settings, loaded from environment variables / .env.
Mirrors what application.yml did in the Spring version, but as a single
typed Pydantic settings object injected wherever config is needed.
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- Database ---
    database_url: str = "postgresql+psycopg2://nosuser:nos_dev_pw@localhost:5433/nosletters"

    # --- AWS / Bedrock ---
    aws_region: str = "us-east-1"
    bedrock_chat_model: str = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
    bedrock_knowledge_base_id: str = ""
    kb_s3_bucket_name: str = ""

    # --- Seeding ---
    seed_enabled: bool = True
    seed_case_count: int = 100


@lru_cache
def get_settings() -> Settings:
    # lru_cache gives us a singleton without a DI framework: Settings() is
    # only ever constructed once, on first access.
    return Settings()
