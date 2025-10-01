# app/menu_manager.py - Menu Bar and Menu Actions Manager

"""
Manages application menu bar and all menu actions
Handles File, View, and Help menus with their respective commands
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import webbrowser
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.app_controller import AppController

from ui.dialogs.about_dialog import show_about_dialog


class MenuManager:
    """
    Manages application menu bar and menu actions
    Provides clean separation of menu logic from main application
    """
    
    def __init__(self, root: tk.Tk, app_controller: 'AppController'):
        """
        Initialize menu manager
        
        Args:
            root: Main Tk window
            app_controller: Reference to main application controller
        """
        self.root = root
        self.app = app_controller
        
        # Create menu bar
        self.create_menu_bar()
    
    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File Menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        
        file_menu.add_command(
            label="Open Logs Directory",
            command=self.open_logs_directory,
            accelerator="Ctrl+L"
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Export Settings...",
            command=self.export_settings
        )
        file_menu.add_command(
            label="Import Settings...",
            command=self.import_settings
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Exit",
            command=self.app.on_closing,
            accelerator="Alt+F4"
        )
        
        # View Menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        
        view_menu.add_command(
            label="Recent Sessions",
            command=self.view_recent_sessions,
            state="disabled"  # Will enable in future
        )
        view_menu.add_separator()
        view_menu.add_command(
            label="Clear Conversation",
            command=self.clear_conversation,
            accelerator="Ctrl+K"
        )
        view_menu.add_command(
            label="Refresh UI",
            command=self.refresh_ui,
            accelerator="F5"
        )
        
        # Help Menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        
        help_menu.add_command(
            label="Show Welcome Guide",
            command=self.show_welcome_guide
        )
        help_menu.add_separator()
        help_menu.add_command(
            label="Documentation",
            command=lambda: webbrowser.open(f"{self.app.REPO_URL}#readme")
        )
        help_menu.add_command(
            label="Check for Updates",
            command=lambda: webbrowser.open(f"{self.app.REPO_URL}/releases")
        )
        help_menu.add_separator()
        help_menu.add_command(
            label="About",
            command=self.show_about
        )
    
    # File Menu Actions
    
    def open_logs_directory(self):
        """Open the logs directory in file explorer"""
        try:
            status_manager = self.app.status_manager
            status_manager.update_status("Opening logs directory...")
            
            log_dir = self.app.settings.get_log_directory()
            
            if not log_dir.exists():
                log_dir.mkdir(parents=True, exist_ok=True)
            
            # Open in file manager
            if os.name == 'nt':  # Windows
                os.startfile(log_dir)
            elif os.name == 'posix':  # macOS/Linux
                import subprocess
                if sys.platform == 'darwin':  # macOS
                    subprocess.run(['open', str(log_dir)])
                else:  # Linux
                    subprocess.run(['xdg-open', str(log_dir)])
            
            status_manager.show_success("Logs directory opened")
            
        except Exception as e:
            self.app.status_manager.show_error(f"Failed to open logs: {str(e)}")
            messagebox.showerror("Error", f"Could not open logs directory:\n{str(e)}")
    
    def export_settings(self):
        """Export settings to file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_filename = f"grok_settings_{timestamp}.json"
            
            file_path = filedialog.asksaveasfilename(
                title="Export Settings",
                defaultextension=".json",
                initialfile=default_filename,
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            
            if file_path:
                self.app.status_manager.update_status("Exporting settings...")
                
                if self.app.settings.export_settings(file_path):
                    messagebox.showinfo("Success", f"Settings exported to:\n{file_path}")
                    self.app.status_manager.show_success("Settings exported")
                else:
                    messagebox.showerror("Error", "Failed to export settings.")
                    self.app.status_manager.show_error("Export failed")
        except Exception as e:
            self.app.status_manager.show_error(f"Export error: {str(e)}")
            messagebox.showerror("Error", f"Export failed:\n{str(e)}")
    
    def import_settings(self):
        """Import settings from file"""
        try:
            file_path = filedialog.askopenfilename(
                title="Import Settings",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            
            if file_path:
                self.app.status_manager.update_status("Importing settings...")
                
                if self.app.settings.import_settings(file_path):
                    messagebox.showinfo(
                        "Success",
                        "Settings imported successfully.\n\nRestart the application for all changes to take effect."
                    )
                    self.app.status_manager.show_success("Settings imported - restart required")
                else:
                    messagebox.showerror("Error", "Failed to import settings.")
                    self.app.status_manager.show_error("Import failed")
        except Exception as e:
            self.app.status_manager.show_error(f"Import error: {str(e)}")
            messagebox.showerror("Error", f"Import failed:\n{str(e)}")
    
    # View Menu Actions
    
    def view_recent_sessions(self):
        """View recent sessions (placeholder for future)"""
        messagebox.showinfo(
            "Coming Soon",
            "Recent sessions viewer will be available in a future update.\n\n"
            "For now, you can view logs in the logs directory."
        )
    
    def clear_conversation(self):
        """Clear the current conversation"""
        if self.app.grok_panel:
            self.app.grok_panel.clear_conversation()
            self.app.status_manager.show_success("Conversation cleared")
    
    def refresh_ui(self):
        """Refresh UI components"""
        try:
            # Update status displays
            if self.app.file_panel:
                stats = self.app.file_panel.file_manager.get_statistics()
                self.app.status_manager.update_file_stats(
                    stats['file_count'], 
                    stats['total_chars']
                )
            
            # Update API status
            if self.app.settings:
                api_key = self.app.settings.get_api_key()
                self.app.status_manager.update_api_status(api_key)
            
            self.app.status_manager.show_success("UI refreshed")
        except Exception as e:
            self.app.status_manager.show_error(f"Refresh failed: {str(e)}")
    
    # Help Menu Actions
    
    def show_welcome_guide(self):
        """Show welcome guide dialog"""
        from ui.dialogs.welcome_dialog import show_welcome_dialog
        show_welcome_dialog(self.root, self.app.settings, force_show=True)
    
    def show_about(self):
        """Show About dialog"""
        show_about_dialog(
            parent=self.root,
            version=self.app.VERSION,
            author=self.app.AUTHOR,
            github_url=self.app.GITHUB_URL,
            x_url=self.app.X_URL,
            repo_url=self.app.REPO_URL
        )
