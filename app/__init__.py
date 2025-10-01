# app/__init__.py - Application Package Initialization

"""
Application package for Grok Codebase Reviewer
Contains main application controller and supporting managers
"""

from app.app_controller import AppController
from app.window_manager import WindowManager
from app.menu_manager import MenuManager
from app.status_manager import StatusManager
from app.event_handlers import EventHandlers

__all__ = [
    'AppController',
    'WindowManager',
    'MenuManager',
    'StatusManager',
    'EventHandlers',
]

__version__ = '1.0.0'