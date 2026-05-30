from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    GOOGLE_API_KEY: str
    OPENROUTER_API_KEY: str

    model_config = {
        "env_file": ".env"
    }


settings = Settings()