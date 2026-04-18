# backend/app/core/config.py
from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/spectra_ai"
    
    # Redis for caching
    REDIS_URL: str = "redis://localhost:6379"
    
    # API Keys
    YOUTUBE_API_KEY: str = os.getenv("YOUTUBE_API_KEY", "")
    TWITTER_BEARER_TOKEN: str = os.getenv("TWITTER_BEARER_TOKEN", "")
    INSTAGRAM_ACCESS_TOKEN: str = os.getenv("INSTAGRAM_ACCESS_TOKEN", "")
    
    # Blockchain
    WEB3_PROVIDER_URL: str = "https://mainnet.infura.io/v3/your-key"
    CONTRACT_ADDRESS: str = "0x..."
    PRIVATE_KEY: str = os.getenv("PRIVATE_KEY", "")
    
    # AI Models
    MODEL_PATH: str = "./models/watermark_detector.pth"
    FINGERPRINT_DIM: int = 512
    
    # Monitoring
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "https://yourdomain.com"]
    
    # Takedown Automation
    TAKEDOWN_WEBHOOK_URL: str = "https://api.dmca.com/takedown"
    
    class Config:
        env_file = ".env"

settings = Settings()