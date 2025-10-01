# app/window_manager.py - Window Setup and Configuration Manager

"""
Manages main window configuration, geometry, icons, and theme
Follows Single Responsibility Principle
"""

import os
import tkinter as tk
from pathlib import Path
from typing import Optional

from config.settings import Settings


class WindowManager:
    """
    Manages main application window configuration
    Handles window setup, geometry, icons, and display properties
    """
    
    def __init__(self, root: tk.Tk, settings: Settings, version: str):
        """
        Initialize window manager
        
        Args:
            root: Main Tk window
            settings: Application settings
            version: Application version string
        """
        self.root = root
        self.settings = settings
        self.version = version
        
        # Setup window
        self.setup_window()
    
    def setup_window(self):
        """Configure main window properties"""
        # Set title
        self.root.title(f"Grok Codebase Reviewer v{self.version}")
        
        # Set initial geometry
        geometry = self.settings.get_window_geometry() if self.settings else "1400x900"
        self.root.geometry(geometry)
        
        # Set minimum size
        self.root.minsize(1000, 600)
        
        # Set icon if available
        self.set_window_icon()
        
        # Configure grid weights for responsive design
        self.root.grid_rowconfigure(0, weight=1)  # Main content
        self.root.grid_rowconfigure(1, weight=0)  # Status bar (fixed height)
        self.root.grid_columnconfigure(0, weight=1)
    
    def set_window_icon(self):
        """Set window icon if available"""
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "..", "assets", "icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception:
            pass  # No icon file, continue without
    
    def update_title(self, file_count: int = 0, char_count: int = 0):
        """
        Update window title with file statistics
        
        Args:
            file_count: Number of selected files
            char_count: Total character count
        """
        if file_count > 0:
            title = f"Grok Codebase Reviewer v{self.version} - {file_count} files ({char_count:,} chars)"
        else:
            title = f"Grok Codebase Reviewer v{self.version}"
        
        self.root.title(title)
    
    def save_geometry(self):
        """Save current window geometry to settings"""
        if self.settings:
            geometry = self.root.geometry()
            self.settings.set_window_geometry(geometry)
    
    def center_on_screen(self):
        """Center window on screen"""
        self.root.update_idletasks()
        
        # Get window size
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        
        # Get screen size
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Calculate position
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        # Set position
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def set_theme(self, theme: str):
        """
        Set application theme (if ttkbootstrap is available)
        
        Args:
            theme: Theme name (e.g., 'darkly', 'flatly')
        """
        try:
            import ttkbootstrap as ttk_bs
            if isinstance(self.root, ttk_bs.Window):
                self.root.style.theme_use(theme)
                if self.settings:
                    self.settings.set_theme(theme)
        except Exception:
            pass  # ttkbootstrap not available or theme invalid
    
    def get_current_geometry(self) -> str:
        """
        Get current window geometry string
        
        Returns:
            Geometry string (e.g., '1400x900+100+100')
        """
        return self.root.geometry()
    
    def maximize_window(self):
        """Maximize the window"""
        try:
            self.root.state('zoomed')  # Windows
        except Exception:
            try:
                self.root.attributes('-zoomed', True)  # Linux
            except Exception:
                pass  # Not supported on this platform
    
    def minimize_window(self):
        """Minimize the window"""
        try:
            self.root.iconify()
        except Exception:
            pass
    
    def restore_window(self):
        """Restore window from minimized/maximized state"""
        try:
            self.root.state('normal')
        except Exception:
            pass
