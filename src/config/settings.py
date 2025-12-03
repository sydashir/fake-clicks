"""Configuration management module"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any, List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Settings:
    """Application settings loaded from config.yaml with env var overrides"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()
        self._apply_env_overrides()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        config_file = Path(self.config_path)
        
        if not config_file.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {self.config_path}\n"
                f"Please copy config.yaml.example to config.yaml and configure it."
            )
        
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
        
        # Expand environment variables in config
        config = self._expand_env_vars(config)
        
        return config
    
    def _expand_env_vars(self, config: Any) -> Any:
        """Recursively expand ${VAR} syntax in config"""
        if isinstance(config, dict):
            return {k: self._expand_env_vars(v) for k, v in config.items()}
        elif isinstance(config, list):
            return [self._expand_env_vars(item) for item in config]
        elif isinstance(config, str) and config.startswith("${") and config.endswith("}"):
            var_name = config[2:-1]
            return os.getenv(var_name, config)
        return config
    
    def _apply_env_overrides(self):
        """Apply environment variable overrides"""
        if os.getenv("HEADLESS"):
            self.config["browser"]["headless"] = os.getenv("HEADLESS").lower() == "true"
        
        if os.getenv("LOG_LEVEL"):
            self.config["logging"]["level"] = os.getenv("LOG_LEVEL")
    
    # Proxy settings
    @property
    def proxy_provider(self) -> str:
        return self.config["proxy"]["provider"]
    
    @property
    def proxy_api_key(self) -> str:
        return self.config["proxy"]["api_key"]
    
    @property
    def proxy_api_url(self) -> str:
        return self.config["proxy"].get("api_url", "")
    
    @property
    def proxy_monthly_limit(self) -> int:
        return self.config["proxy"]["monthly_limit"]
    
    @property
    def proxy_rotation_strategy(self) -> str:
        return self.config["proxy"]["rotation_strategy"]
    
    # Browser settings
    @property
    def browser_headless(self) -> bool:
        return self.config["browser"]["headless"]
    
    @property
    def browser_timeout(self) -> int:
        return self.config["browser"]["timeout"]
    
    @property
    def viewport_sizes(self) -> List[tuple]:
        """Get list of (width, height) tuples"""
        widths = self.config["browser"]["viewport_width"]
        heights = self.config["browser"]["viewport_height"]
        return [(w, h) for w in widths for h in heights]
    
    @property
    def user_agents(self) -> List[str]:
        return self.config["browser"].get("user_agents", [])
    
    # Behavior settings
    @property
    def scroll_range(self) -> tuple:
        return (
            self.config["behavior"]["scroll_min_times"],
            self.config["behavior"]["scroll_max_times"]
        )
    
    @property
    def scroll_distance_range(self) -> tuple:
        return (
            self.config["behavior"]["scroll_min_distance"],
            self.config["behavior"]["scroll_max_distance"]
        )
    
    @property
    def dwell_time_range(self) -> tuple:
        return (
            self.config["behavior"]["dwell_time_min"],
            self.config["behavior"]["dwell_time_max"]
        )
    
    @property
    def typing_speed_range(self) -> tuple:
        return (
            self.config["behavior"]["typing_speed_min"],
            self.config["behavior"]["typing_speed_max"]
        )
    
    @property
    def click_targets(self) -> List[str]:
        return self.config["behavior"]["click_targets"]
    
    # SERP settings
    @property
    def search_engine_url(self) -> str:
        return self.config["serp"]["search_engine"]
    
    @property
    def max_serp_pages(self) -> int:
        return self.config["serp"]["max_pages"]
    
    @property
    def retry_attempts(self) -> int:
        return self.config["serp"]["retry_attempts"]
    
    @property
    def page_load_timeout(self) -> int:
        return self.config["serp"]["page_load_timeout"]
    
    # Target settings
    @property
    def target_domain(self) -> str:
        return self.config["target"]["domain"]
    
    @property
    def brand_name(self) -> str:
        return self.config["target"]["brand_name"]
    
    # Logging settings
    @property
    def log_level(self) -> str:
        return self.config["logging"]["level"]
    
    @property
    def log_directory(self) -> str:
        return self.config["logging"]["log_directory"]
    
    @property
    def max_log_file_size(self) -> int:
        return self.config["logging"]["max_file_size"]
    
    @property
    def console_output(self) -> bool:
        return self.config["logging"].get("console_output", True)
    
    # Database settings
    @property
    def database_path(self) -> str:
        return self.config["database"]["path"]
