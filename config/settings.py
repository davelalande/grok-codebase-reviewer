# config/settings.py - User Preferences, API Keys, Model Defaults (Updated)

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional


class Settings:
    """
    Manages user preferences, API configuration, and application state.
    Provides secure storage for API keys and persistent settings.
    
    Updated with:
    - Welcome dialog preference
    - Logs in ./logs folder (project root)
    """
    
    def __init__(self):
        self.config_dir = Path.home() / ".grok_codebase_reviewer"
        self.config_file = self.config_dir / "config.json"
        
        # NEW: Logs go to project root ./logs folder for easy access
        self.log_dir = Path.cwd() / "logs"
        
        # Default settings
        self.defaults = {
            "api_key": "",
            "default_model": "grok-code-fast-1",
            "window_geometry": "1400x900",
            "last_directory": str(Path.home()),
            "template_preferences": {},
            "file_extensions": [".py", ".txt", ".md", ".js", ".html", ".css", ".json", ".yaml", ".yml"],
            "exclude_patterns": [".git", "__pycache__", ".pyc", "node_modules", ".env", ".venv"],
            "auto_save_logs": True,
            "max_log_files": 50,
            "theme": "darkly",
            "request_files_default": False,
            "show_welcome": True  # NEW: Show welcome dialog on first run
        }
        
        self.settings = self.defaults.copy()
        self.ensure_config_directory()
        self.load()
        
    def ensure_config_directory(self):
        """Create configuration and log directories if they don't exist"""
        try:
            self.config_dir.mkdir(exist_ok=True)
            self.log_dir.mkdir(exist_ok=True)  # Create ./logs in project root
        except Exception as e:
            print(f"Warning: Could not create config directory: {e}")
            
    def load(self):
        """Load settings from config file"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    saved_settings = json.load(f)
                    
                # Merge saved settings with defaults (in case new defaults were added)
                self.settings.update(saved_settings)
                
                # Validate and clean up settings
                self._validate_settings()
                
        except Exception as e:
            print(f"Warning: Could not load settings: {e}")
            print("Using default settings")
            
    def save(self):
        """Save current settings to config file"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save settings: {e}")
            
    def _validate_settings(self):
        """Validate and clean up loaded settings"""
        # Ensure file extensions are valid
        if not isinstance(self.settings.get("file_extensions"), list):
            self.settings["file_extensions"] = self.defaults["file_extensions"]
            
        # Ensure exclude patterns are valid
        if not isinstance(self.settings.get("exclude_patterns"), list):
            self.settings["exclude_patterns"] = self.defaults["exclude_patterns"]
            
        # Validate model name
        valid_models = ["grok-code-fast-1", "grok-4-fast-reasoning", "grok-4-fast-non-reasoning"]
        if self.settings.get("default_model") not in valid_models:
            self.settings["default_model"] = self.defaults["default_model"]
    
    # Welcome Dialog Methods (NEW)
    
    def should_show_welcome(self) -> bool:
        """Check if welcome dialog should be shown"""
        return self.settings.get("show_welcome", True)
    
    def set_show_welcome(self, show: bool):
        """Set whether to show welcome dialog on startup"""
        self.settings["show_welcome"] = show
        self.save()
    
    # API Key Methods
    
    def get_api_key(self) -> str:
        """Get API key from settings or environment variable"""
        # First check environment variable (takes precedence)
        env_key = os.getenv('GROK_API_KEY') or os.getenv('XAI_API_KEY')
        if env_key:
            return env_key
            
        # Fall back to saved settings
        return self.settings.get("api_key", "")
        
    def set_api_key(self, api_key: str):
        """Set API key in settings (not environment)"""
        self.settings["api_key"] = api_key
        self.save()
    
    # Model Methods
    
    def get_default_model(self) -> str:
        """Get the default model for new sessions"""
        return self.settings.get("default_model", "grok-code-fast-1")
        
    def set_default_model(self, model: str):
        """Set the default model"""
        self.settings["default_model"] = model
        self.save()
    
    # File Extension Methods
    
    def get_file_extensions(self) -> list:
        """Get list of file extensions to include"""
        return self.settings.get("file_extensions", self.defaults["file_extensions"])
        
    def add_file_extension(self, extension: str):
        """Add a new file extension to include"""
        extensions = self.get_file_extensions()
        if extension not in extensions:
            extensions.append(extension)
            self.settings["file_extensions"] = extensions
            self.save()
    
    # Exclude Pattern Methods
    
    def get_exclude_patterns(self) -> list:
        """Get list of patterns to exclude when scanning directories"""
        return self.settings.get("exclude_patterns", self.defaults["exclude_patterns"])
    
    # Directory Methods
    
    def get_last_directory(self) -> str:
        """Get the last directory used for file selection"""
        return self.settings.get("last_directory", str(Path.home()))
        
    def set_last_directory(self, directory: str):
        """Set the last directory used for file selection"""
        self.settings["last_directory"] = directory
        self.save()
    
    # Window Methods
    
    def get_window_geometry(self) -> str:
        """Get saved window geometry"""
        return self.settings.get("window_geometry", "1400x900")
        
    def set_window_geometry(self, geometry: str):
        """Save window geometry"""
        self.settings["window_geometry"] = geometry
        self.save()
    
    # Log Methods (UPDATED)
    
    def get_log_directory(self) -> Path:
        """Get the directory for conversation logs (now in project root ./logs)"""
        return self.log_dir
        
    def should_auto_save_logs(self) -> bool:
        """Check if logs should be automatically saved"""
        return self.settings.get("auto_save_logs", True)
        
    def get_max_log_files(self) -> int:
        """Get maximum number of log files to keep"""
        return self.settings.get("max_log_files", 50)
    
    # Theme Methods
    
    def get_theme(self) -> str:
        """Get UI theme preference"""
        return self.settings.get("theme", "darkly")
        
    def set_theme(self, theme: str):
        """Set UI theme preference"""
        self.settings["theme"] = theme
        self.save()
    
    # Template Methods
    
    def get_template_preference(self, template_name: str) -> Dict[str, Any]:
        """Get preferences for a specific template"""
        prefs = self.settings.get("template_preferences", {})
        return prefs.get(template_name, {})
        
    def set_template_preference(self, template_name: str, preferences: Dict[str, Any]):
        """Set preferences for a specific template"""
        if "template_preferences" not in self.settings:
            self.settings["template_preferences"] = {}
        self.settings["template_preferences"][template_name] = preferences
        self.save()
    
    # Request Files Methods
    
    def get_request_files_default(self) -> bool:
        """Get default state for 'request files' checkbox"""
        return self.settings.get("request_files_default", False)
        
    def set_request_files_default(self, default: bool):
        """Set default state for 'request files' checkbox"""
        self.settings["request_files_default"] = default
        self.save()
    
    # Import/Export Methods
    
    def export_settings(self, file_path: str) -> bool:
        """Export settings to a file for backup/sharing"""
        try:
            # Create export data without sensitive information
            export_data = self.settings.copy()
            export_data["api_key"] = ""  # Don't export API key
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2)
                
            return True
        except Exception as e:
            print(f"Failed to export settings: {e}")
            return False
            
    def import_settings(self, file_path: str) -> bool:
        """Import settings from a file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                imported_settings = json.load(f)
                
            # Don't import API key for security
            if "api_key" in imported_settings:
                del imported_settings["api_key"]
                
            # Merge with current settings
            self.settings.update(imported_settings)
            self._validate_settings()
            self.save()
            
            return True
        except Exception as e:
            print(f"Failed to import settings: {e}")
            return False
    
    # Reset Methods
    
    def reset_to_defaults(self):
        """Reset all settings to defaults (except API key)"""
        api_key = self.settings.get("api_key", "")
        self.settings = self.defaults.copy()
        self.settings["api_key"] = api_key  # Preserve API key
        self.save()
        
    def __str__(self) -> str:
        """String representation for debugging (without sensitive data)"""
        safe_settings = self.settings.copy()
        if safe_settings.get("api_key"):
            safe_settings["api_key"] = "***HIDDEN***"
        return f"Settings: {safe_settings}"