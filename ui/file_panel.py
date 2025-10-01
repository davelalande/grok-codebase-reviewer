# ui/file_panel.py - File Selection, Compilation, Clear All

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from pathlib import Path
from typing import Callable, Optional, List

try:
    import ttkbootstrap as ttk_bs
    from ttkbootstrap.constants import *
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    BOOTSTRAP_AVAILABLE = False

from core.file_manager import FileManager


class FilePanel(ttk.Frame):
    """
    File selection panel for choosing and managing codebase files.
    Provides file/folder selection, compilation, and clear all functionality.
    """
    
    def __init__(self, parent, on_files_changed: Callable = None, on_compilation_ready: Callable = None):
        super().__init__(parent)
        
        self.on_files_changed = on_files_changed
        self.on_compilation_ready = on_compilation_ready
        self.preview_callback: Optional[Callable] = None
        
        # Initialize file manager
        self.file_manager = FileManager()
        
        self.setup_ui()
        self.update_stats()
        
    def setup_ui(self):
        """Create the file panel UI"""
        # Configure grid weights
        self.grid_rowconfigure(1, weight=1)  # File list takes most space
        self.grid_columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(self, text="📁 Selected Files", font=("", 11, "bold"))
        title_label.grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        # File list with scrollbar
        list_frame = ttk.Frame(self)
        list_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        
        self.file_listbox = tk.Listbox(
            list_frame,
            selectmode=tk.EXTENDED,
            font=("Consolas", 9) if os.name == 'nt' else ("Monaco", 9),
            height=15
        )
        self.file_listbox.grid(row=0, column=0, sticky="nsew")
        
        # Scrollbar for file list
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.file_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.file_listbox.configure(yscrollcommand=scrollbar.set)
        
        # Button frame
        button_frame = ttk.Frame(self)
        button_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)
        
        # Add Files button
        if BOOTSTRAP_AVAILABLE:
            self.add_files_btn = ttk_bs.Button(
                button_frame, 
                text="📄 Add Files",
                command=self.add_files,
                bootstyle=PRIMARY
            )
        else:
            self.add_files_btn = ttk.Button(
                button_frame, 
                text="📄 Add Files",
                command=self.add_files
            )
        self.add_files_btn.grid(row=0, column=0, sticky="ew", padx=(0, 2))
        
        # Add Folder button
        if BOOTSTRAP_AVAILABLE:
            self.add_folder_btn = ttk_bs.Button(
                button_frame,
                text="📂 Add Folder", 
                command=self.add_folder,
                bootstyle=PRIMARY
            )
        else:
            self.add_folder_btn = ttk.Button(
                button_frame,
                text="📂 Add Folder", 
                command=self.add_folder
            )
        self.add_folder_btn.grid(row=0, column=1, sticky="ew", padx=(2, 0))
        
        # Remove and Clear buttons
        action_frame = ttk.Frame(self)
        action_frame.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        action_frame.grid_columnconfigure(0, weight=1)
        action_frame.grid_columnconfigure(1, weight=1)
        
        # Remove Selected button
        if BOOTSTRAP_AVAILABLE:
            self.remove_btn = ttk_bs.Button(
                action_frame,
                text="❌ Remove Selected",
                command=self.remove_selected,
                bootstyle=WARNING
            )
        else:
            self.remove_btn = ttk.Button(
                action_frame,
                text="❌ Remove Selected",
                command=self.remove_selected
            )
        self.remove_btn.grid(row=0, column=0, sticky="ew", padx=(0, 2))
        
        # Clear All button
        if BOOTSTRAP_AVAILABLE:
            self.clear_btn = ttk_bs.Button(
                action_frame,
                text="🗑️ Clear All",
                command=self.clear_all,
                bootstyle=DANGER
            )
        else:
            self.clear_btn = ttk.Button(
                action_frame,
                text="🗑️ Clear All",
                command=self.clear_all
            )
        self.clear_btn.grid(row=0, column=1, sticky="ew", padx=(2, 0))
        
        # Compile button
        if BOOTSTRAP_AVAILABLE:
            self.compile_btn = ttk_bs.Button(
                self,
                text="⚙️ Compile Codebase",
                command=self.compile_files,
                bootstyle=SUCCESS,
                state="disabled"
            )
        else:
            self.compile_btn = ttk.Button(
                self,
                text="⚙️ Compile Codebase",
                command=self.compile_files,
                state="disabled"
            )
        self.compile_btn.grid(row=4, column=0, sticky="ew", pady=(0, 10))
        
        # Statistics frame
        stats_frame = ttk.LabelFrame(self, text="Statistics", padding=10)
        stats_frame.grid(row=5, column=0, sticky="ew", pady=(0, 10))
        
        self.stats_label = ttk.Label(stats_frame, text="Files: 0\nCharacters: 0", justify="left")
        self.stats_label.grid(row=0, column=0, sticky="w")
        
        # Open Log button
        if BOOTSTRAP_AVAILABLE:
            self.log_btn = ttk_bs.Button(
                self,
                text="📖 Open Log",
                command=self.open_log,
                bootstyle=INFO
            )
        else:
            self.log_btn = ttk.Button(
                self,
                text="📖 Open Log",
                command=self.open_log
            )
        self.log_btn.grid(row=6, column=0, sticky="ew")
        
    def add_files(self):
        """Open file dialog to add individual files"""
        # Get allowed extensions for file dialog
        extensions = self.file_manager.get_file_extensions()
        
        # Create file type filters
        file_types = [
            ("Python files", "*.py"),
            ("Text files", "*.txt"),
            ("Markdown files", "*.md"),
            ("JavaScript files", "*.js"),
            ("Web files", "*.html *.css"),
            ("Config files", "*.json *.yaml *.yml"),
            ("All allowed", " ".join(f"*{ext}" for ext in extensions)),
            ("All files", "*.*")
        ]
        
        files = filedialog.askopenfilenames(
            title="Select Files to Add",
            filetypes=file_types,
            initialdir=self._get_last_directory()
        )
        
        if files:
            self._save_last_directory(os.path.dirname(files[0]))
            self._add_files_to_list(list(files))
            
    def add_folder(self):
        """Open folder dialog to add all files from a directory"""
        folder = filedialog.askdirectory(
            title="Select Folder to Add",
            initialdir=self._get_last_directory()
        )
        
        if folder:
            self._save_last_directory(folder)
            
            # Show progress dialog for large directories
            progress_window = self._create_progress_window("Scanning directory...")
            
            try:
                # Add directory (this handles filtering automatically)
                added_count, errors = self.file_manager.add_directory(folder, recursive=True)
                
                # Close progress window
                progress_window.destroy()
                
                # Update UI
                self._refresh_file_list()
                self.update_stats()
                
                # Show results
                if errors:
                    error_msg = f"Added {added_count} files.\n\nErrors:\n" + "\n".join(errors[:10])
                    if len(errors) > 10:
                        error_msg += f"\n... and {len(errors) - 10} more errors"
                    messagebox.showwarning("Folder Added with Errors", error_msg)
                else:
                    messagebox.showinfo("Folder Added", f"Successfully added {added_count} files from {folder}")
                    
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("Error", f"Failed to add folder:\n{str(e)}")
                
    def remove_selected(self):
        """Remove selected files from the list"""
        selected_indices = list(self.file_listbox.curselection())
        
        if not selected_indices:
            messagebox.showwarning("No Selection", "Please select files to remove.")
            return
            
        # Remove files (in reverse order to maintain indices)
        self.file_manager.remove_files(selected_indices)
        
        # Update UI
        self._refresh_file_list()
        self.update_stats()
        
    def clear_all(self):
        """Clear all selected files"""
        if not self.file_manager.get_file_count():
            return
            
        result = messagebox.askyesno(
            "Clear All Files", 
            f"Remove all {self.file_manager.get_file_count()} selected files?"
        )
        
        if result:
            self.file_manager.clear_all()
            self._refresh_file_list()
            self.update_stats()
            
            # Notify other components
            if self.preview_callback:
                self.preview_callback("")
                
    def compile_files(self):
        """Compile all selected files into a single document"""
        if not self.file_manager.get_file_count():
            messagebox.showwarning("No Files", "Please add files to compile.")
            return
            
        try:
            # Show progress
            progress_window = self._create_progress_window("Compiling codebase...")
            
            # Compile files
            compiled_content = self.file_manager.compile_codebase()
            
            # Close progress window
            progress_window.destroy()
            
            # Notify listeners
            if self.on_compilation_ready:
                self.on_compilation_ready(compiled_content)
                
            messagebox.showinfo("Compilation Complete", 
                               f"Successfully compiled {self.file_manager.get_file_count()} files.")
            
        except Exception as e:
            if 'progress_window' in locals():
                progress_window.destroy()
            messagebox.showerror("Compilation Error", f"Failed to compile files:\n{str(e)}")
            
    def open_log(self):
        """Open the conversation log directory"""
        try:
            # This will be implemented when we have settings
            log_dir = Path.home() / ".grok_codebase_reviewer" / "logs"
            
            if log_dir.exists():
                # Open in file manager
                if os.name == 'nt':  # Windows
                    os.startfile(log_dir)
                elif os.name == 'posix':  # macOS/Linux
                    os.system(f'open "{log_dir}"' if os.uname().sysname == 'Darwin' else f'xdg-open "{log_dir}"')
            else:
                messagebox.showinfo("No Logs", "No conversation logs found yet.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Could not open log directory:\n{str(e)}")
            
    def set_preview_callback(self, callback: Callable):
        """Set callback for updating preview panel"""
        self.preview_callback = callback
        
    def update_stats(self):
        """Update the statistics display"""
        stats = self.file_manager.get_statistics()
        
        stats_text = f"Files: {stats['file_count']:,}\nCharacters: {stats['total_chars']:,}"
        if stats['file_count'] > 0:
            stats_text += f"\nAvg Size: {stats['average_file_size']:,} bytes"
            
        self.stats_label.config(text=stats_text)
        
        # Enable/disable compile button
        has_files = stats['file_count'] > 0
        self.compile_btn.config(state="normal" if has_files else "disabled")
        
        # Notify listeners of changes
        if self.on_files_changed:
            self.on_files_changed(stats['file_count'], stats['total_chars'])
            
    def _add_files_to_list(self, file_paths: List[str]):
        """Add files to the manager and refresh UI"""
        added_count, errors = self.file_manager.add_files(file_paths)
        
        self._refresh_file_list()
        self.update_stats()
        
        if errors:
            error_msg = f"Added {added_count} files.\n\nErrors:\n" + "\n".join(errors[:5])
            if len(errors) > 5:
                error_msg += f"\n... and {len(errors) - 5} more errors"
            messagebox.showwarning("Files Added with Errors", error_msg)
            
    def _refresh_file_list(self):
        """Refresh the file list display"""
        self.file_listbox.delete(0, tk.END)
        
        for file_info in self.file_manager.get_file_list():
            # Show just the filename (not full path) and file size
            filename = file_info.path.name  # Just the filename, not full path
            size_str = self._format_file_size(file_info.size)
            display_text = f"{filename} ({size_str})"
            self.file_listbox.insert(tk.END, display_text)
            
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
            
    def _get_last_directory(self) -> str:
        """Get the last used directory"""
        # This would use settings when available
        return str(Path.home())
        
    def _save_last_directory(self, directory: str):
        """Save the last used directory"""
        # This would use settings when available
        pass
        
    def _create_progress_window(self, message: str):
        """Create a simple progress window"""
        progress = tk.Toplevel(self)
        progress.title("Working...")
        progress.geometry("300x100")
        progress.transient(self)
        progress.grab_set()
        
        # Center on parent
        progress.geometry("+%d+%d" % (
            self.winfo_toplevel().winfo_x() + 50,
            self.winfo_toplevel().winfo_y() + 50
        ))
        
        ttk.Label(progress, text=message, font=("", 10)).pack(expand=True)
        progress.update()
        
        return progress