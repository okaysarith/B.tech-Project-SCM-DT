# Configuration  module for system(Azure keys, endpoints)

from pydantic_settings import BaseSettings
from pydantic import validator  
from typing import List, Optional
import os

class Settings(BaseSettings):#instantiated by pydantic automatically so that env vars can be read
    # Azure Configuration u need to know what u are using
    AZURE_TENANT_ID: str
    AZURE_CLIENT_ID: str
    AZURE_CLIENT_SECRET: str
    AZURE_DIGITAL_TWINS_URL: str
    AZURE_IOT_HUB_CONNECTION_STRING: str
    AZURE_SIGNALR_CONNECTION_STRING: Optional[str] = None
    AZURE_TSI_ENVIRONMENT_FQDN: Optional[str] = None
    
    # settong up a Database Configuration 
    DATABASE_URL: str = "sqlite:///./supply_chain_dt.db"
    
    # API Configuration
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # Security
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1", "*"]
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    # Real-time Configuration
    SIGNALR_HUB_NAME: str = "DigitalTwinHub"
    TELEMETRY_UPDATE_INTERVAL: int = 5  # seconds
    
    # Digital Twin Configuration
    DEFAULT_FACTORY_MODEL: str = "dtmi:supplychaindt:Factory;1"
    DEFAULT_SHIPMENT_MODEL: str = "dtmi:supplychaindt:Shipment;1"
    DEFAULT_RETAILER_MODEL: str = "dtmi:supplychaindt:Retailer;1"
    
    @validator('CORS_ORIGINS', pre=True)
    def assemble_cors_origins(cls, v):
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        return v
    
    @validator('ALLOWED_HOSTS', pre=True)
    def assemble_allowed_hosts(cls, v):
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'
        case_sensitive = True

# Create settings instance
settings = Settings()
