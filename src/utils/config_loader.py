"""
Configuration loader for GEM Trading V2
"""

import yaml
from pathlib import Path
from typing import Dict, Any, Optional
import os
from dotenv import load_dotenv


class ConfigLoader:
    """Load and manage configuration"""
    
    def __init__(self, config_path: str = "config/default_config.yaml"):
        """
        Initialize config loader
        
        Args:
            config_path: Path to config file
        """
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}
        self._load_env()
        self._load_config()
    
    def _load_env(self):
        """Load environment variables"""
        load_dotenv()
    
    def _load_config(self):
        """Load YAML configuration"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")
        
        with open(self.config_path, 'r') as f:
            self.config = yaml.safe_load(f)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get config value by key (supports nested keys with dots)
        
        Args:
            key: Config key (e.g., 'trading.risk_percentage')
            default: Default value if key not found
            
        Returns:
            Config value
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def get_env(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """
        Get environment variable
        
        Args:
            key: Environment variable name
            default: Default value
            
        Returns:
            Environment variable value
        """
        return os.getenv(key, default)
    
    def load_preset(self, preset_name: str):
        """
        Load preset configuration
        
        Args:
            preset_name: Preset name (e.g., 'balanced')
        """
        preset_path = Path(f"config/presets/{preset_name}.yaml")
        
        if not preset_path.exists():
            raise FileNotFoundError(f"Preset not found: {preset_path}")
        
        with open(preset_path, 'r') as f:
            preset_config = yaml.safe_load(f)
        
        # Merge preset with default config
        self._merge_config(preset_config)
    
    def _merge_config(self, new_config: Dict[str, Any]):
        """Merge new config into existing config"""
        self._deep_merge(self.config, new_config)
    
    def _deep_merge(self, base: Dict, update: Dict):
        """Deep merge two dictionaries"""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value
    
    def save(self, path: Optional[str] = None):
        """
        Save current config to file
        
        Args:
            path: Save path (uses default if None)
        """
        save_path = Path(path) if path else self.config_path
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(save_path, 'w') as f:
            yaml.dump(self.config, f, default_flow_style=False)
