# app/status_manager.py - Status Bar Management

"""
Manages status bar display and updates
Handles status messages, file stats, and API status indicators
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime
from typing import Optional

try:
    import ttkbootstrap as ttk_bs
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    BOOTSTRAP_AVAILABLE = False


class StatusManager:
    """
    Manages application status bar
    Provides methods for updating status messages, file stats, and API status
    """
    
    def __init__(self, root: tk.Tk):
        """
        Initialize status manager
        
        Args:
            root: Main Tk window
        """
        self.root = root
        
        # Status bar components
        self.status_label: Optional[ttk.Label] = None
        self.file_count_label: Optional[ttk.Label] = None
        self.char_count_label: Optional[ttk.Label] = None
        self.api_status_label: Optional[ttk.Label] = None
        
        # Create status bar
        self.create_status_bar()
    
    def create_status_bar(self):
        """Create status bar at bottom of window"""
        # Status bar frame
        if BOOTSTRAP_AVAILABLE:
            status_frame = ttk_bs.Frame(self.root, padding=(10, 5))
        else:
            status_frame = ttk.Frame(self.root, padding=(10, 5))
        
        status_frame.grid(row=1, column=0, sticky="ew")
        status_frame.grid_columnconfigure(0, weight=1)
        
        # Left side - Status message
        self.status_label = ttk.Label(status_frame, text="Ready", font=("", 9))
        self.status_label.grid(row=0, column=0, sticky="w")
        
        # Right side - Info labels
        info_frame = ttk.Frame(status_frame)
        info_frame.grid(row=0, column=1, sticky="e")
        
        # File count
        self.file_count_label = ttk.Label(info_frame, text="Files: 0", font=("", 9))
        self.file_count_label.pack(side="left", padx=(0, 15))
        
        # Character count
        self.char_count_label = ttk.Label(info_frame, text="Chars: 0", font=("", 9))
        self.char_count_label.pack(side="left", padx=(0, 15))
        
        # API status
        self.api_status_label = ttk.Label(
            info_frame, 
            text="API: Not configured", 
            font=("", 9), 
            foreground="orange"
        )
        self.api_status_label.pack(side="left")
    
    def update_status(self, message: str, duration: int = 0):
        """
        Update status bar message
        
        Args:
            message: Status message to display
            duration: If > 0, automatically clear after this many milliseconds
        """
        if self.status_label:
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.status_label.config(text=f"[{timestamp}] {message}")
            
            if duration > 0:
                self.root.after(duration, lambda: self.update_status("Ready"))
    
    def update_file_stats(self, file_count: int, char_count: int):
        """
        Update file and character count in status bar
        
        Args:
            file_count: Number of files
            char_count: Total character count
        """
        if self.file_count_label:
            self.file_count_label.config(text=f"Files: {file_count}")
        
        if self.char_count_label:
            self.char_count_label.config(text=f"Chars: {char_count:,}")
    
    def update_api_status(self, api_key: str):
        """
        Update API status indicator
        
        Args:
            api_key: Current API key (for validation)
        """
        if not self.api_status_label:
            return
        
        if not api_key or len(api_key) < 10:
            self.api_status_label.config(
                text="API: Not configured", 
                foreground="orange"
            )
        else:
            self.api_status_label.config(
                text="API: Configured ✓", 
                foreground="green"
            )
    
    def show_progress(self, message: str, progress: float = 0.0):
        """
        Show progress message (for long operations)
        
        Args:
            message: Progress message
            progress: Progress value (0.0 to 1.0)
        """
        if progress > 0:
            percentage = int(progress * 100)
            full_message = f"{message} ({percentage}%)"
        else:
            full_message = message
        
        self.update_status(full_message)
    
    def clear_status(self):
        """Clear status message to 'Ready'"""
        self.update_status("Ready")
    
    def show_error(self, error_message: str, duration: int = 5000):
        """
        Show error message in status bar
        
        Args:
            error_message: Error message to display
            duration: How long to show error (milliseconds)
        """
        self.update_status(f"✗ {error_message}", duration=duration)
    
    def show_success(self, success_message: str, duration: int = 3000):
        """
        Show success message in status bar
        
        Args:
            success_message: Success message to display
            duration: How long to show message (milliseconds)
        """
        self.update_status(f"✓ {success_message}", duration=duration)
    
    def show_warning(self, warning_message: str, duration: int = 4000):
        """
        Show warning message in status bar
        
        Args:
            warning_message: Warning message to display
            duration: How long to show warning (milliseconds)
        """
        self.update_status(f"⚠ {warning_message}", duration=duration)
