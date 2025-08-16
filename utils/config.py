"""
Configuration Module for VaultMind
Handles application configuration and environment variables
"""

import os
from typing import Dict, Any, Optional
from dataclasses import dataclass
import streamlit as st

@dataclass
class VaultMindConfig:
    """VaultMind application configuration"""
    app_name: str = "VaultMind GenAI Knowledge Assistant"
    version: str = "2.0 Enterprise"
    debug: bool = False
    
    # API Keys
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    google_api_key: Optional[str] = None
    
    # Database settings
    vector_db_path: str = "./vector_db"
    faiss_index_path: str = "./faiss_indexes"
    
    # Processing settings
    default_chunk_size: int = 500
    default_overlap: int = 50
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    
    # UI settings
    page_title: str = "VaultMind GenAI"
    page_icon: str = "🧠"
    layout: str = "wide"
    
    # Security settings
    session_timeout: int = 3600  # 1 hour
    max_login_attempts: int = 3
    
    # Cloud settings
    default_aws_region: str = "us-east-1"
    default_azure_location: str = "eastus"
    default_gcp_zone: str = "us-central1-a"

class ConfigManager:
    """Configuration manager for VaultMind"""
    
    def __init__(self):
        self.config = VaultMindConfig()
        self._load_environment_variables()
        self._load_streamlit_config()
    
    def _load_environment_variables(self):
        """Load configuration from environment variables"""
        # API Keys
        self.config.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.config.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
        self.config.google_api_key = os.getenv("GOOGLE_API_KEY")
        
        # Debug mode
        self.config.debug = os.getenv("DEBUG", "false").lower() == "true"
        
        # Database paths
        self.config.vector_db_path = os.getenv("VECTOR_DB_PATH", "./vector_db")
        self.config.faiss_index_path = os.getenv("FAISS_INDEX_PATH", "./faiss_indexes")
        
        # Processing settings
        self.config.default_chunk_size = int(os.getenv("DEFAULT_CHUNK_SIZE", "500"))
        self.config.default_overlap = int(os.getenv("DEFAULT_OVERLAP", "50"))
        self.config.max_file_size = int(os.getenv("MAX_FILE_SIZE", str(100 * 1024 * 1024)))
    
    def _load_streamlit_config(self):
        """Configure Streamlit settings"""
        st.set_page_config(
            page_title=self.config.page_title,
            page_icon=self.config.page_icon,
            layout=self.config.layout,
            initial_sidebar_state="expanded"
        )
    
    def get_config(self) -> VaultMindConfig:
        """Get current configuration"""
        return self.config
    
    def update_config(self, updates: Dict[str, Any]):
        """Update configuration values"""
        for key, value in updates.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
    
    def validate_api_keys(self) -> Dict[str, bool]:
        """Validate API key availability"""
        return {
            "openai": bool(self.config.openai_api_key),
            "anthropic": bool(self.config.anthropic_api_key),
            "google": bool(self.config.google_api_key)
        }
    
    def get_supported_formats(self) -> list:
        """Get supported file formats"""
        return [".pdf", ".docx", ".txt", ".md", ".csv", ".xlsx", ".pptx"]
    
    def get_cloud_regions(self) -> Dict[str, list]:
        """Get available cloud regions"""
        return {
            "aws": [
                "us-east-1", "us-west-2", "eu-west-1", "ap-southeast-1",
                "us-east-2", "us-west-1", "eu-central-1", "ap-northeast-1"
            ],
            "azure": [
                "eastus", "westus2", "westeurope", "southeastasia",
                "centralus", "northeurope", "eastasia", "japaneast"
            ],
            "gcp": [
                "us-central1-a", "us-west1-a", "europe-west1-a", "asia-southeast1-a",
                "us-east1-a", "europe-west2-a", "asia-northeast1-a", "australia-southeast1-a"
            ]
        }
    
    def create_directories(self):
        """Create necessary directories"""
        directories = [
            self.config.vector_db_path,
            self.config.faiss_index_path,
            "./logs",
            "./uploads",
            "./exports"
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def get_environment_info(self) -> Dict[str, Any]:
        """Get environment information"""
        return {
            "app_name": self.config.app_name,
            "version": self.config.version,
            "debug": self.config.debug,
            "python_version": os.sys.version,
            "working_directory": os.getcwd(),
            "api_keys_configured": self.validate_api_keys()
        }
