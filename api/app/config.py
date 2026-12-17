from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings. Defaults are safe for local development."""

    database_url: str = "sqlite+aiosqlite:///./privacy_route.db"

    # Fireworks (optional in local dev; deterministic fallback is used without a key)
    fireworks_api_key: str = ""
    fireworks_base_url: str = "https://api.fireworks.ai/inference/v1"
    fireworks_model_extract: str = "auto"
    fireworks_model_draft: str = "auto"

    # Budgeted external fallback (never used for the bulk registry audit)
    jina_api_key: str = ""
    firecrawl_api_key: str = ""
    jina_daily_request_limit: int = 100
    jina_token_budget_per_request: int = 20_000
    jina_monthly_token_limit: int = 8_000_000
    firecrawl_daily_request_limit: int = 50
    firecrawl_monthly_credit_limit: int = 900

    registry_csv_url: str = "https://cppa.ca.gov/data_broker_registry/registry.csv"
    registry_year: int = 2026
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
