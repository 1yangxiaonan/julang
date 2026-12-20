from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+psycopg2://julang:julang_dev_2026@localhost:5432/julang"
    REDIS_URL: str = "redis://localhost:6379/0"
    JWT_SECRET: str = "dev_secret_change_me_in_production_0123456789abcdef"
    JWT_EXPIRE_HOURS: int = 72
    CORS_ORIGINS: str = "http://localhost:8080,http://127.0.0.1:8080"

    # 风控参数
    WARN_THRESHOLD: int = 3        # 触发封禁所需 L1 命中次数
    BAN_HOURS: int = 24            # 临时封禁时长（小时）
    WARN_WINDOW_HOURS: int = 24    # 命中统计窗口（超过则清零重计）

    class Config:
        env_file = ".env"


def get_settings() -> Settings:
    return Settings()
