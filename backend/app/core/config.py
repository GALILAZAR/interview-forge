from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str
    jwt_secret: str = Field(min_length=32)
    jwt_expiry_minutes: int = Field(default=10080, ge=1)
    client_url: str = "http://localhost:5173"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    gemini_transcription_model: str = "gemini-2.5-flash"
    assemblyai_api_key: str = ""
    murf_api_key: str = ""

    @property
    def sqlalchemy_url(self):
        return self.database_url.replace("postgres://", "postgresql+psycopg://", 1).replace(
            "postgresql://", "postgresql+psycopg://", 1
        )


@lru_cache
def get_settings():
    return Settings()
