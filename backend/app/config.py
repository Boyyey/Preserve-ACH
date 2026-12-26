from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./achomi.db"
    cors_origins: str = "http://localhost:3000"
    media_dir: str = "./media"
    export_dir: str = "../data/exports"
    reviewer_api_keys: str = ""

    model_config = {"env_file": ".env"}


settings = Settings()
