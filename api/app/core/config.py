from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str

    llm_provider: str = "openrouter"
    llm_model: str

    openrouter_api_key: str | None = None

    model_config = SettingsConfigDict(
        extra="ignore",
    )


settings = Settings()
