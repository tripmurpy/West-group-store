import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    PROJECT_NAME: str = "Graha Chatbot CS Backend"
    VERSION: str = "1.0.0"
    
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", os.getenv("QWEN_API_KEY", ""))
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    LLM_MODEL_NAME: str = "qwen/qwen3.5-flash-02-23"
    EMBEDDING_MODEL_NAME: str = "qwen/qwen3-embedding-8b"
    VISION_MODEL_NAME: str = "google/gemini-flash-1.5"

    
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
    
    # RAG Settings
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200

settings = Settings()
