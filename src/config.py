from pydantic_settings import SettingsConfigDict, BaseSettings


class Settings(BaseSettings):
    app_name: str = "FastAPI with mongo"
    app_version: str = "v1"
    debug: bool = True
    MONGODB_URI: str
    JWT_SECRET: str
    JWT_ALGORITHM: str
    REDIS_HOST :str = 'localhost'
    REDIS_PORT :int = 6379

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


Config = Settings()
