# app/app_controller.py - Main Application Controller

"""
Main application controller for Grok Codebase Reviewer
Coordinates between UI panels, managers, and core logic
Follows Single Responsibility Principle - delegates to specialized managers
"""

import sys
import tkinter as tk
from typing import Optional
from datetime import datetime
import hashlib

try:
    import ttkbootstrap as ttk_bs
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    BOOTSTRAP_AVAILABLE = False

from config.settings import Settings
from core.submission_handler import SubmissionHandler
from core.response_handler import ResponseHandler

# Import managers
from app.window_manager import WindowManager
from app.menu_manager import MenuManager
from app.status_manager import StatusManager
from app.event_handlers import EventHandlers

# Import UI panels
from ui.file_panel import FilePanel
from ui.preview_panel import PreviewPanel
from ui.grok_panel import GrokPanel

# Import dialogs
from ui.dialogs.welcome_dialog import show_welcome_dialog


class AppController:
    """
    Main application controller
    Coordinates UI, business logic, and manages application lifecycle
    """
    
    VERSION = "1.0.0"
    AUTHOR = "Dave Lalande"
    GITHUB_URL = "https://github.com/davelalande"
    X_URL = "https://x.com/davelalande"
    REPO_URL = "https://github.com/davelalande/grok-codebase-reviewer"
    
    def __init__(self):
        """Initialize application controller"""
        print("Initializing Grok Codebase Reviewer...")
        
        # Initialize settings first
        self.settings = Settings()
        print("✓ Settings loaded")
        
        # Create main window
        if BOOTSTRAP_AVAILABLE:
            self.root = ttk_bs.Window(themename="darkly")
        else:
            self.root = tk.Tk()
        print("✓ Main window created")
        
        # Initialize managers
        self.window_manager = WindowManager(self.root, self.settings, self.VERSION)
        self.status_manager = StatusManager(self.root)
        self.menu_manager = MenuManager(self.root, self)
        self.event_handlers = EventHandlers(self)
        
        print("✓ Managers initialized")
        
        # Initialize handlers
        self.submission_handler = SubmissionHandler(
            settings=self.settings,
            on_progress=self.event_handlers.on_submission_progress,
            on_complete=self.event_handlers.on_submission_complete
        )
        
        self.response_handler = ResponseHandler(
            logger=self.submission_handler.get_logger()
        )
        
        print("✓ Handlers initialized")
        
        # State management
        self.compiled_codebase = ""
        self.current_submission = None
        
        # Duplicate submission detection
        self.last_codebase_hash = None
        self.last_submission_time = None
        self.last_submission_hash = None
        
        # Initialize UI panels
        self.file_panel: Optional[FilePanel] = None
        self.preview_panel: Optional[PreviewPanel] = None
        self.grok_panel: Optional[GrokPanel] = None
        
        # Setup UI
        self.create_ui()
        print("✓ UI created successfully")
        
        # Setup keyboard shortcuts
        self.event_handlers.setup_keyboard_shortcuts()
        print("✓ Keyboard shortcuts configured")
        
        # Initial status
        self.status_manager.update_status("Ready")
        self.status_manager.update_api_status(self.settings.get_api_key())
        
        # Show welcome dialog on first run
        if self.settings.should_show_welcome():
            self.root.after(500, lambda: show_welcome_dialog(self.root, self.settings))
        
        print("✓ Application ready!")
    
    def create_ui(self):
        """Create the main UI layout"""
        # Create main container with padding
        main_frame = tk.Frame(self.root, padx=10, pady=10) if not BOOTSTRAP_AVAILABLE else ttk_bs.Frame(self.root, padding=10)
        main_frame.grid(row=0, column=0, sticky="nsew")
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=2)
        main_frame.grid_columnconfigure(2, weight=1)
        
        # Create the three panels
        self.file_panel = FilePanel(
            main_frame,
            on_files_changed=self.event_handlers.on_files_changed,
            on_compilation_ready=self.event_handlers.on_compilation_ready
        )
        self.file_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        
        self.preview_panel = PreviewPanel(
            main_frame,
            on_compile_request=self.event_handlers.on_compile_request,
            on_template_changed=self.event_handlers.on_template_changed
        )
        self.preview_panel.grid(row=0, column=1, sticky="nsew", padx=5)
        
        self.grok_panel = GrokPanel(
            main_frame,
            settings=self.settings,
            on_submit_request=self.event_handlers.on_submit_request,
            on_api_key_changed=self.event_handlers.on_api_key_changed
        )
        self.grok_panel.grid(row=0, column=2, sticky="nsew", padx=(5, 0))
        
        # Connect panels
        self.connect_panels()
    
    def connect_panels(self):
        """Setup communication between panels"""
        # File panel updates preview panel
        self.file_panel.set_preview_callback(self.preview_panel.update_codebase_preview)
        
        # Preview panel can trigger file compilation
        self.preview_panel.set_file_manager(self.file_panel.file_manager)
        
        # Grok panel can access compiled codebase
        self.grok_panel.set_codebase_getter(lambda: self.compiled_codebase)
    
    def run(self):
        """Start the application main loop"""
        print("Starting main application loop...")
        
        # Handle window closing
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Start main loop
        self.root.mainloop()
    
    def on_closing(self):
        """Handle application shutdown"""
        print("Shutting down application...")
        try:
            # Cancel any pending submissions
            if self.submission_handler:
                self.submission_handler.cancel()
                self.submission_handler.logger.end_session(success=True)
                print("✓ Pending submissions cancelled")
                print("✓ Session logged")
            
            # Save settings
            if self.settings:
                self.settings.save()
                print("✓ Settings saved")
            
            # Clean shutdown of panels
            if self.grok_panel and hasattr(self.grok_panel, 'shutdown'):
                self.grok_panel.shutdown()
                print("✓ Grok panel cleaned up")
        
        except Exception as e:
            print(f"Error during shutdown: {e}")
        finally:
            print("✓ Application closed")
            self.root.destroy()
    
    # Getters for managers (used by MenuManager and EventHandlers)
    def get_settings(self) -> Settings:
        """Get settings instance"""
        return self.settings
    
    def get_submission_handler(self) -> SubmissionHandler:
        """Get submission handler instance"""
        return self.submission_handler
    
    def get_response_handler(self) -> ResponseHandler:
        """Get response handler instance"""
        return self.response_handler
    
    def get_window_manager(self) -> WindowManager:
        """Get window manager instance"""
        return self.window_manager
