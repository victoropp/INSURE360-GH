from typing import List, Optional
try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings
from pydantic import Field
try:
    from pydantic import validator
except ImportError:
    from pydantic import field_validator as validator
import secrets

class Settings(BaseSettings):
    APP_NAME: str = "Insure360-GH"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    API_V1_STR: str = "/api/v1"
    
    DATABASE_URL: str = "sqlite+aiosqlite:///./insure360.db"
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 40
    
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CACHE_TTL: int = 3600
    
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    KAFKA_GROUP_ID: str = "insure360-consumer-group"
    
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"
    
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    UPLOAD_FOLDER: str = "/var/insure360/uploads"
    MAX_UPLOAD_SIZE: int = 10485760
    
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: Optional[int] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_EMAIL: Optional[str] = None
    EMAILS_FROM_NAME: Optional[str] = None
    
    MOMO_API_URL: Optional[str] = None
    MOMO_API_KEY: Optional[str] = None
    MOMO_API_SECRET: Optional[str] = None
    
    NIC_API_URL: Optional[str] = None
    NIC_API_KEY: Optional[str] = None
    NIC_SUBMISSION_ENDPOINT: str = "/sdr/submit"
    
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    ENABLE_TRACING: bool = True
    JAEGER_AGENT_HOST: str = "localhost"
    JAEGER_AGENT_PORT: int = 6831
    
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_FILE: str = "/var/log/insure360/app.log"
    
    IFRS17_MODELS: List[str] = ["GMM", "PAA", "VFA"]
    OCI_POLICIES: List[str] = ["OCI", "PnL"]
    RA_METHODS: List[str] = ["ConfidenceLevel", "CostOfCapital"]
    
    SOLVENCY_WARNING_THRESHOLD: float = 1.5
    SOLVENCY_CRITICAL_THRESHOLD: float = 1.2
    
    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v):
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()