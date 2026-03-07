"""Application configuration settings."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "Clinical Documentation Assistant"
    app_version: str = "0.1.0"
    environment: str = "development"
    app_env: Optional[str] = None
    debug: bool = False
    
    # AWS Configuration
    aws_region: str = "us-east-1"
    aws_default_region: Optional[str] = None
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    
    # AWS Bedrock
    bedrock_model_id: str = "anthropic.claude-3-sonnet-20240229-v1:0"
    bedrock_region: Optional[str] = None
    
    # S3
    s3_bucket_name: Optional[str] = None
    
    # DynamoDB
    dynamodb_table_name: Optional[str] = None
    dynamodb_region: Optional[str] = None
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = True
    
    # Logging
    log_level: str = "INFO"
    
    # Performance
    max_note_length: int = 5000
    summarization_timeout: int = 10
    
    # Privacy
    enable_privacy_validation: bool = True
    
    # Security
    secret_key: Optional[str] = None
    allowed_origins: Optional[str] = None
    cors_origins: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Allow extra fields in .env


settings = Settings()
