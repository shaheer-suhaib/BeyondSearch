"""
Configuration management for BeyondSearch.
"""

import os
from typing import Dict, Any, Optional
from pydantic import BaseSettings, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # OpenAI Configuration
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4", env="OPENAI_MODEL")
    openai_max_tokens: int = Field(default=4000, env="OPENAI_MAX_TOKENS")
    
    # Search API Configuration
    duckduckgo_api_key: Optional[str] = Field(None, env="DUCKDUCKGO_API_KEY")
    bing_api_key: Optional[str] = Field(None, env="BING_API_KEY")
    bing_endpoint: str = Field(
        default="https://api.bing.microsoft.com/v7.0/search",
        env="BING_ENDPOINT"
    )
    
    # Application Configuration
    debug: bool = Field(default=True, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    environment: str = Field(default="development", env="ENVIRONMENT")
    
    # Future API Configuration
    api_host: str = Field(default="localhost", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")
    cors_origins: str = Field(
        default='["http://localhost:3000", "http://localhost:8080"]',
        env="CORS_ORIGINS"
    )
    
    # Database Configuration (Future)
    database_url: str = Field(default="sqlite:///./beyondsearch.db", env="DATABASE_URL")
    
    # Frontend Configuration (Future)
    frontend_url: str = Field(default="http://localhost:3000", env="FRONTEND_URL")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_agent_config(agent_name: str) -> Dict[str, Any]:
    """Get configuration for a specific agent."""
    base_config = {
        "name": agent_name,
        "enabled": True,
        "max_retries": 3,
        "timeout": 30,
        "model": settings.openai_model,
        "max_tokens": settings.openai_max_tokens,
        "temperature": 0.7,
    }
    
    # Agent-specific configurations
    agent_configs = {
        "detection": {
            **base_config,
            "temperature": 0.3,  # More deterministic for detection
            "custom_prompt": None,
        },
        "diversification": {
            **base_config,
            "temperature": 0.8,  # More creative for diversification
            "custom_prompt": None,
        },
        "output": {
            **base_config,
            "temperature": 0.5,  # Balanced for output formatting
            "custom_prompt": None,
        }
    }
    
    return agent_configs.get(agent_name, base_config)


def get_workflow_config() -> Dict[str, Any]:
    """Get the complete workflow configuration."""
    return {
        "agents": {
            "detection": get_agent_config("detection"),
            "diversification": get_agent_config("diversification"),
            "output": get_agent_config("output"),
        },
        "search_apis": ["duckduckgo"],  # Default to DuckDuckGo
        "max_diversification_results": 5,
        "min_relevance_score": 0.5,
        "enable_caching": True,
        "cache_ttl": 3600,  # 1 hour
    }


def validate_config() -> bool:
    """Validate that all required configuration is present."""
    required_vars = [
        "openai_api_key",
    ]
    
    missing_vars = []
    for var in required_vars:
        if not getattr(settings, var, None):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"Missing required environment variables: {', '.join(missing_vars)}")
        print("Please check your .env file or environment variables.")
        return False
    
    return True


# Configuration validation on import
if not validate_config():
    print("Configuration validation failed. Please check your environment setup.")
