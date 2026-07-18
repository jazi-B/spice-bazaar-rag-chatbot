import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

# Load environment variables from .env file relative to this config file
load_dotenv(dotenv_path=Path(__file__).parent / ".env")

class Settings(BaseSettings):
    # API Keys
    GOOGLE_API_KEY: str = ""
    GROQ_API_KEY: str = ""

    # Model Settings
    LLM_MODEL: str = "llama-3.1-8b-instant"
    EMBEDDING_MODEL: str = "models/gemini-embedding-001"

    # Database Settings
    CHROMA_DB_DIR: str = str(Path(__file__).parent / "data" / "chroma_db")
    
    # Ingestion settings
    RESTAURANT_PDF_PATH: str = str(Path(__file__).parent / "data" / "restaurant.pdf")
    RESTAURANT_TXT_PATH: str = str(Path(__file__).parent / "data" / "restaurant.txt")
    INGEST_HASH_PATH: str = str(Path(__file__).parent / "data" / "ingest_hash.txt")

    # FastAPI settings
    API_V1_STR: str = "/api"
    PROJECT_NAME: str = "Spice Bazaar Chatbot Backend"

    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).parent / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

# Ensure necessary data directories exist
os.makedirs(os.path.dirname(settings.CHROMA_DB_DIR), exist_ok=True)
