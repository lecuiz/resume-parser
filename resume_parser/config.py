from functools import lru_cache

from pydantic_settings import BaseSettings

from resume_parser.exceptions import ConfigurationError


class Settings(BaseSettings):
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    def require_gemini_api_key(self) -> str:
        if not self.gemini_api_key:
            raise ConfigurationError(
                "GEMINI_API_KEY is not set. "
                "Add it to your .env file or export it as an environment variable."
            )
        return self.gemini_api_key


@lru_cache
def get_settings() -> Settings:
    return Settings()
