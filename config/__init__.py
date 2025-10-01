# config/__init__.py - Configuration Module Initialization

"""
Configuration module for Grok Codebase Reviewer

This module provides:
- Settings management for user preferences and API configuration
- Template system for common code analysis prompts
- Persistent storage of user preferences
"""

from .settings import Settings
from .templates import TemplateManager, PromptTemplate, get_template_manager

__all__ = [
    'Settings',
    'TemplateManager',
    'PromptTemplate',
    'get_template_manager',
]

__version__ = '1.0.0'
