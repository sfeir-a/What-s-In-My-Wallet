from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from functools import lru_cache
from pathlib import Path

# Get the project root directory (3 levels up from this file)
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent


class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        case_sensitive=False,
        extra='ignore'  # Ignore extra fields in .env file
    )
    
    # API Settings
    api_title: str = "WhatsInMyWallet API"
    api_version: str = "0.1.0"
    api_port: int = 8000
    
    # Database
    database_url: str = "sqlite+aiosqlite:///../../data/finance.db"
    
    # JWT Authentication
    jwt_secret_key: str = "change-this-secret-key-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Plaid Configuration
    plaid_client_id: str = ""
    plaid_secret: str = ""
    plaid_env: str = "sandbox"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
