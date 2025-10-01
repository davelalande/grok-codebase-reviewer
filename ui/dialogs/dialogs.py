# ui/dialogs/dialogs.py - COMPLETE FILE (Cost Dialog + File Save Dialog with Timestamps)

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Dict, List, Optional, Any, Tuple
import os
from pathlib import Path
from datetime import datetime

try:
    import ttkbootstrap as ttk_bs
    from ttkbootstrap.constants import *
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    BOOTSTRAP_AVAILABLE = False

from core.cost_calculator import CostEstimate


class CostConfirmationDialog:
    """
    Pre-submission dialog showing cost breakdown and confirmation.
    Provides transparent cost information before API submission.
    
    UNCHANGED - This is the original from your codebase
    """
    
    def __init__(self, parent, cost_estimate: CostEstimate, message_preview: str = "",
                 codebase_stats: Dict[str, Any] = None):
        self.parent = parent
        self.cost_estimate = cost_estimate
        self.message_preview = message_preview[:200] + "..." if len(message_preview) > 200 else message_preview
        self.codebase_stats = codebase_stats or {}
        self.result = False
        
        self.dialog = None
        self.create_dialog()
        
    def create_dialog(self):
        """Create the cost confirmation dialog"""
        # Create dialog window
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Submission Cost Breakdown")
        
        # Set modal properties
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Prevent resizing
        self.dialog.resizable(False, False)
        
        # Set initial size
        dialog_width = 600
        dialog_height = 650
        self.dialog.geometry(f"{dialog_width}x{dialog_height}")
        
        # Force parent update
        self.parent.update_idletasks()
        
        # Center on parent
        self.center_dialog_improved()
        
        # Force window to front
        self.dialog.lift()
        self.dialog.attributes('-topmost', True)
        self.dialog.after(100, lambda: self.dialog.attributes('-topmost', False))
        
        # Handle window close button
        self.dialog.protocol("WM_DELETE_WINDOW", self.cancel)
        
        # Main frame with padding
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill="both", expand=True)
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="📊 Submission Details & Cost", 
            font=("", 14, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Create notebook for organized display
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill="both", expand=True, pady=(0, 20))
        
        # Overview tab
        overview_frame = ttk.Frame(notebook, padding=15)
        notebook.add(overview_frame, text="Overview")
        self.create_overview_tab(overview_frame)
        
        # Cost Details tab
        cost_frame = ttk.Frame(notebook, padding=15)
        notebook.add(cost_frame, text="Cost Breakdown")
        self.create_cost_tab(cost_frame)
        
        # Content Preview tab
        preview_frame = ttk.Frame(notebook, padding=15)
        notebook.add(preview_frame, text="Content Preview")
        self.create_preview_tab(preview_frame)
        
        # BUTTON FRAME
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", side="bottom", pady=(20, 0))
        
        # Cancel button
        if BOOTSTRAP_AVAILABLE:
            cancel_btn = ttk_bs.Button(
                button_frame,
                text="Cancel",
                command=self.cancel,
                bootstyle=OUTLINE,
                width=12
            )
        else:
            cancel_btn = ttk.Button(button_frame, text="Cancel", command=self.cancel, width=12)
        cancel_btn.pack(side="left")
        
        # Submit button
        if BOOTSTRAP_AVAILABLE:
            submit_btn = ttk_bs.Button(
                button_frame,
                text="🚀 Submit to Grok",
                command=self.submit,
                bootstyle=SUCCESS,
                width=18
            )
        else:
            submit_btn = ttk.Button(button_frame, text="🚀 Submit to Grok", command=self.submit, width=18)
        submit_btn.pack(side="right")
        
        # Final UI update
        self.dialog.update_idletasks()
        
        # Ensure dialog is visible
        self.dialog.deiconify()
        
        # Focus submit button
        submit_btn.focus_set()
        
        # Bind keyboard shortcuts
        self.dialog.bind('<Return>', lambda e: self.submit())
        self.dialog.bind('<Escape>', lambda e: self.cancel())
        
    def center_dialog_improved(self):
        """Center the dialog on the parent window"""
        parent_x = self.parent.winfo_x()
        parent_y = self.parent.winfo_y()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        
        dialog_width = 600
        dialog_height = 650
        
        # Calculate center position
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        # Ensure on screen
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        
        if x < 0:
            x = 10
        elif x + dialog_width > screen_width:
            x = screen_width - dialog_width - 10
        
        if y < 0:
            y = 10
        elif y + dialog_height > screen_height:
            y = screen_height - dialog_height - 10
        
        self.dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
        
    def create_overview_tab(self, parent):
        """Create the overview tab"""
        # Model and basic info
        info_frame = ttk.LabelFrame(parent, text="Submission Summary", padding=10)
        info_frame.pack(fill="x", pady=(0, 15))
        
        # Model info
        ttk.Label(info_frame, text="Model:", font=("", 10, "bold")).grid(row=0, column=0, sticky="w", pady=2)
        ttk.Label(info_frame, text=self.cost_estimate.model_id).grid(row=0, column=1, sticky="w", padx=(10, 0), pady=2)
        
        # Token estimates
        ttk.Label(info_frame, text="Input Tokens:", font=("", 10, "bold")).grid(row=1, column=0, sticky="w", pady=2)
        ttk.Label(info_frame, text=f"{self.cost_estimate.estimated_input_tokens:,}").grid(row=1, column=1, sticky="w", padx=(10, 0), pady=2)
        
        ttk.Label(info_frame, text="Est. Output Tokens:", font=("", 10, "bold")).grid(row=2, column=0, sticky="w", pady=2)
        ttk.Label(info_frame, text=f"{self.cost_estimate.estimated_output_tokens:,}").grid(row=2, column=1, sticky="w", padx=(10, 0), pady=2)
        
        if self.cost_estimate.estimated_reasoning_tokens > 0:
            ttk.Label(info_frame, text="Est. Reasoning Tokens:", font=("", 10, "bold")).grid(row=3, column=0, sticky="w", pady=2)
            ttk.Label(info_frame, text=f"{self.cost_estimate.estimated_reasoning_tokens:,}").grid(row=3, column=1, sticky="w", padx=(10, 0), pady=2)
        
        # Cost summary
        cost_frame = ttk.LabelFrame(parent, text="Cost Summary", padding=10)
        cost_frame.pack(fill="x", pady=(0, 15))
        
        # Total cost
        total_frame = ttk.Frame(cost_frame)
        total_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(total_frame, text="Total Estimated Cost:", font=("", 12, "bold")).pack(side="left")
        
        cost = self.cost_estimate.total_cost
        if cost < 0.01:
            cost_color = "green"
        elif cost < 0.10:
            cost_color = "orange"
        else:
            cost_color = "red"
        
        cost_label = ttk.Label(
            total_frame, 
            text=f"${cost:.6f}",
            font=("", 12, "bold"),
            foreground=cost_color
        )
        cost_label.pack(side="right")
        
        if cost > 0.05:
            warning_text = "⚠️ This submission is relatively expensive. Consider using a smaller codebase or different model."
            warning_label = ttk.Label(cost_frame, text=warning_text, foreground="orange", wraplength=500)
            warning_label.pack(pady=(5, 0))
            
        # Codebase stats
        if self.codebase_stats:
            stats_frame = ttk.LabelFrame(parent, text="Codebase Statistics", padding=10)
            stats_frame.pack(fill="x")
            
            file_count = self.codebase_stats.get("file_count", 0)
            total_chars = self.codebase_stats.get("total_chars", 0)
            
            ttk.Label(stats_frame, text=f"Files: {file_count:,}").pack(anchor="w")
            ttk.Label(stats_frame, text=f"Characters: {total_chars:,}").pack(anchor="w")
            
            if "extensions" in self.codebase_stats:
                ext_text = ", ".join(f"{ext}({count})" for ext, count in self.codebase_stats["extensions"].items())
                ttk.Label(stats_frame, text=f"Types: {ext_text}").pack(anchor="w")
                
    def create_cost_tab(self, parent):
        """Create the detailed cost breakdown tab"""
        columns = ("Component", "Tokens", "Rate (per 1M)", "Cost")
        tree = ttk.Treeview(parent, columns=columns, show="headings", height=8)
        tree.pack(fill="both", expand=True, pady=(0, 15))
        
        tree.heading("Component", text="Component")
        tree.heading("Tokens", text="Tokens")
        tree.heading("Rate (per 1M)", text="Rate (per 1M tokens)")
        tree.heading("Cost", text="Cost (USD)")
        
        tree.column("Component", width=150)
        tree.column("Tokens", width=100, anchor="e")
        tree.column("Rate (per 1M)", width=120, anchor="e")
        tree.column("Cost", width=100, anchor="e")
        
        # Add rows
        if self.cost_estimate.cached_tokens > 0:
            new_tokens = self.cost_estimate.estimated_input_tokens - self.cost_estimate.cached_tokens
            tree.insert("", "end", values=(
                "Input (Cached)", 
                f"{self.cost_estimate.cached_tokens:,}",
                "$0.05",
                f"${self.cost_estimate.cached_cost:.6f}"
            ))
            tree.insert("", "end", values=(
                "Input (New)",
                f"{new_tokens:,}",
                "$0.20",
                f"${self.cost_estimate.input_cost:.6f}"
            ))
        else:
            tree.insert("", "end", values=(
                "Input",
                f"{self.cost_estimate.estimated_input_tokens:,}",
                "$0.20",
                f"${self.cost_estimate.input_cost:.6f}"
            ))
            
        output_rate = 1.50 if 'code' in self.cost_estimate.model_id else 0.50
        tree.insert("", "end", values=(
            "Output",
            f"{self.cost_estimate.estimated_output_tokens:,}",
            f"${output_rate:.2f}",
            f"${self.cost_estimate.output_cost:.6f}"
        ))
        
        if self.cost_estimate.estimated_reasoning_tokens > 0:
            tree.insert("", "end", values=(
                "Reasoning",
                f"{self.cost_estimate.estimated_reasoning_tokens:,}",
                "$0.50",
                f"${self.cost_estimate.reasoning_cost:.6f}"
            ))
            
        total_tokens = (self.cost_estimate.estimated_input_tokens + 
                       self.cost_estimate.estimated_output_tokens + 
                       self.cost_estimate.estimated_reasoning_tokens)
        tree.insert("", "end", values=(
            "TOTAL",
            f"{total_tokens:,}",
            "-",
            f"${self.cost_estimate.total_cost:.6f}"
        ), tags=("total",))
        
        tree.tag_configure("total", background="#e6f3ff", font=("", 10, "bold"))
        
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        note_text = ("💡 Tip: Reasoning models provide deeper analysis but cost more. "
                    "For simple reviews, consider the non-reasoning model to save costs.")
        note_label = ttk.Label(parent, text=note_text, wraplength=500, foreground="gray")
        note_label.pack(pady=(10, 0))
        
    def create_preview_tab(self, parent):
        """Create the content preview tab"""
        if self.message_preview:
            msg_frame = ttk.LabelFrame(parent, text="Message Preview", padding=10)
            msg_frame.pack(fill="x", pady=(0, 15))
            
            msg_text = tk.Text(msg_frame, height=4, wrap=tk.WORD, font=("", 9))
            msg_text.pack(fill="x")
            msg_text.insert("1.0", self.message_preview)
            msg_text.config(state="disabled")
            
        explanation_frame = ttk.LabelFrame(parent, text="How Costs Are Calculated", padding=10)
        explanation_frame.pack(fill="both", expand=True)
        
        explanation_text = """Token Estimation Method:
• Characters ÷ 4 = Base tokens (rough average for English)
• Code content gets 20% multiplier (more tokens per character)
• Output estimated based on task type (30-60% of input)
• Reasoning tokens estimated at 20% of input for complex analysis

Cost Structure:
• Input tokens: $0.20 per 1M tokens
• Cached tokens: $0.05 per 1M tokens (75% savings!)
• Output tokens: $0.50-$1.50 per 1M tokens (varies by model)
• Reasoning tokens: $0.50 per 1M tokens (for reasoning models)

These are estimates. Actual costs may vary slightly based on:
• Exact tokenization (varies by content)
• Actual output length (depends on response complexity)
• Caching effectiveness (depends on conversation history)"""
        
        explanation_label = ttk.Label(explanation_frame, text=explanation_text, justify="left")
        explanation_label.pack(anchor="w")
        
    def submit(self):
        """User confirmed submission"""
        self.result = True
        self.dialog.destroy()
        
    def cancel(self):
        """User cancelled submission"""
        self.result = False
        self.dialog.destroy()
        
    def show(self) -> bool:
        """Show the dialog and return the result"""
        self.dialog.wait_visibility()
        self.dialog.focus_force()
        self.dialog.wait_window()
        return self.result


class FileSaveDialog:
    """
    Dialog for saving extracted code files from Grok responses.
    UPDATED: Adds timestamps to filenames for uniqueness
    """
    
    def __init__(self, parent, extracted_files: List[Dict[str, str]]):
        self.parent = parent
        self.extracted_files = extracted_files
        self.selected_files = set(range(len(extracted_files)))
        self.save_directory = str(Path.home())
        
        # NEW: Add timestamps checkbox
        self.add_timestamps = tk.BooleanVar(value=True)  # Default: enabled
        
        self.dialog = None
        self.result = {"saved": False, "files_saved": [], "directory": ""}
        
        if extracted_files:
            self.create_dialog()
        
    def create_dialog(self):
        """Create the file save dialog"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Save Extracted Files")
        self.dialog.geometry("800x650")  # Slightly taller for new option
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center on parent
        self.center_dialog()
        
        # Main frame
        main_frame = ttk.Frame(self.dialog, padding=15)
        main_frame.pack(fill="both", expand=True)
        
        # Title
        title_label = ttk.Label(
            main_frame,
            text=f"📁 Save {len(self.extracted_files)} Extracted Files",
            font=("", 14, "bold")
        )
        title_label.pack(pady=(0, 15))
        
        # Directory selection
        dir_frame = ttk.LabelFrame(main_frame, text="Save Directory", padding=10)
        dir_frame.pack(fill="x", pady=(0, 15))
        dir_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Label(dir_frame, text="Directory:").grid(row=0, column=0, sticky="w")
        
        self.dir_var = tk.StringVar(value=self.save_directory)
        dir_entry = ttk.Entry(dir_frame, textvariable=self.dir_var, width=50)
        dir_entry.grid(row=0, column=1, sticky="ew", padx=(10, 10))
        
        browse_btn = ttk.Button(dir_frame, text="Browse", command=self.browse_directory)
        browse_btn.grid(row=0, column=2)
        
        # NEW: Timestamp checkbox
        timestamp_check = ttk.Checkbutton(
            dir_frame,
            text="📅 Add timestamps to filenames (e.g., cli_20250930_140532.py)",
            variable=self.add_timestamps,
            command=self.update_preview
        )
        timestamp_check.grid(row=1, column=0, columnspan=3, sticky="w", pady=(10, 0))
        
        # File list with checkboxes
        files_frame = ttk.LabelFrame(main_frame, text="Files to Save", padding=10)
        files_frame.pack(fill="both", expand=True, pady=(0, 15))
        files_frame.grid_rowconfigure(0, weight=1)
        files_frame.grid_columnconfigure(0, weight=1)
        
        # Create treeview
        columns = ("Select", "Filename", "Preview", "Size", "Type")
        self.file_tree = ttk.Treeview(files_frame, columns=columns, show="headings", height=8)
        self.file_tree.pack(fill="both", expand=True, side="left")
        
        # Configure columns
        self.file_tree.heading("Select", text="Save")
        self.file_tree.heading("Filename", text="Original Filename")
        self.file_tree.heading("Preview", text="Save As")
        self.file_tree.heading("Size", text="Size")
        self.file_tree.heading("Type", text="Type")
        
        self.file_tree.column("Select", width=50, anchor="center")
        self.file_tree.column("Filename", width=200)
        self.file_tree.column("Preview", width=250)
        self.file_tree.column("Size", width=80, anchor="e")
        self.file_tree.column("Type", width=80)
        
        # Add files to tree
        self.populate_file_tree()
        
        # Bind selection events
        self.file_tree.bind("<Button-1>", self.on_file_click)
        self.file_tree.bind("<Double-1>", self.preview_file)
        
        # Scrollbar
        tree_scrollbar = ttk.Scrollbar(files_frame, orient="vertical", command=self.file_tree.yview)
        tree_scrollbar.pack(side="right", fill="y")
        self.file_tree.configure(yscrollcommand=tree_scrollbar.set)
        
        # Selection controls
        select_frame = ttk.Frame(main_frame)
        select_frame.pack(fill="x", pady=(0, 15))
        
        ttk.Button(select_frame, text="Select All", command=self.select_all).pack(side="left", padx=(0, 10))
        ttk.Button(select_frame, text="Select None", command=self.select_none).pack(side="left", padx=(0, 10))
        ttk.Button(select_frame, text="Preview File", command=self.preview_selected).pack(side="left", padx=(0, 10))
        
        # Status label
        self.status_label = ttk.Label(select_frame, text=f"{len(self.selected_files)} files selected")
        self.status_label.pack(side="right")
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x")
        
        ttk.Button(button_frame, text="Cancel", command=self.cancel).pack(side="left")
        
        if BOOTSTRAP_AVAILABLE:
            save_btn = ttk_bs.Button(
                button_frame,
                text="💾 Save Selected Files",
                command=self.save_files,
                bootstyle=SUCCESS
            )
        else:
            save_btn = ttk.Button(button_frame, text="💾 Save Selected Files", command=self.save_files)
        save_btn.pack(side="right")
    
    def populate_file_tree(self):
        """Populate the file tree with files"""
        for i, file_info in enumerate(self.extracted_files):
            filename = file_info["filename"]
            content = file_info["content"]
            size = f"{len(content):,} chars"
            file_type = Path(filename).suffix.upper() or "TXT"
            
            # Generate preview filename with timestamp
            preview_filename = self.get_timestamped_filename(filename)
            
            self.file_tree.insert("", "end", iid=i, values=(
                "✓", filename, preview_filename, size, file_type
            ))
    
    def get_timestamped_filename(self, filename: str) -> str:
        """
        Generate timestamped filename
        
        Example: cli.py -> cli_20250930_140532.py
        """
        if not self.add_timestamps.get():
            return filename
        
        path = Path(filename)
        stem = path.stem
        suffix = path.suffix
        
        # Generate timestamp: YYYYMMDD_HHMMSS
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Construct new filename
        new_filename = f"{stem}_{timestamp}{suffix}"
        
        # If there's a directory path, preserve it
        if path.parent != Path('.'):
            return str(path.parent / new_filename)
        else:
            return new_filename
    
    def update_preview(self):
        """Update the preview column when timestamp checkbox changes"""
        for i in range(len(self.extracted_files)):
            item_values = list(self.file_tree.item(str(i), "values"))
            original_filename = item_values[1]  # Original filename
            
            # Update preview filename
            preview_filename = self.get_timestamped_filename(original_filename)
            item_values[2] = preview_filename
            
            self.file_tree.item(str(i), values=item_values)
    
    def center_dialog(self):
        """Center dialog on parent"""
        self.dialog.update_idletasks()
        parent_x = self.parent.winfo_x()
        parent_y = self.parent.winfo_y()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        
        dialog_width = self.dialog.winfo_width()
        dialog_height = self.dialog.winfo_height()
        
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        self.dialog.geometry(f"+{x}+{y}")
        
    def browse_directory(self):
        """Browse for save directory"""
        directory = filedialog.askdirectory(
            title="Select Directory to Save Files",
            initialdir=self.save_directory
        )
        if directory:
            self.save_directory = directory
            self.dir_var.set(directory)
            
    def on_file_click(self, event):
        """Handle file selection toggle"""
        item = self.file_tree.identify_row(event.y)
        if item:
            file_index = int(item)
            values = list(self.file_tree.item(item, "values"))
            
            if file_index in self.selected_files:
                self.selected_files.remove(file_index)
                values[0] = ""
            else:
                self.selected_files.add(file_index)
                values[0] = "✓"
            
            self.file_tree.item(item, values=values)
            self.update_status()
            
    def select_all(self):
        """Select all files"""
        self.selected_files = set(range(len(self.extracted_files)))
        for i in range(len(self.extracted_files)):
            values = list(self.file_tree.item(str(i), "values"))
            values[0] = "✓"
            self.file_tree.item(str(i), values=values)
        self.update_status()
        
    def select_none(self):
        """Deselect all files"""
        self.selected_files.clear()
        for i in range(len(self.extracted_files)):
            values = list(self.file_tree.item(str(i), "values"))
            values[0] = ""
            self.file_tree.item(str(i), values=values)
        self.update_status()
        
    def update_status(self):
        """Update status label"""
        count = len(self.selected_files)
        self.status_label.config(text=f"{count} files selected")
        
    def preview_file(self, event):
        """Preview selected file"""
        self.preview_selected()
        
    def preview_selected(self):
        """Preview the selected file"""
        selection = self.file_tree.selection()
        if selection:
            file_index = int(selection[0])
            file_info = self.extracted_files[file_index]
            
            # Create preview window
            preview = tk.Toplevel(self.dialog)
            preview.title(f"Preview: {file_info['filename']}")
            preview.geometry("600x400")
            preview.transient(self.dialog)
            
            # Preview text
            text_frame = ttk.Frame(preview, padding=10)
            text_frame.pack(fill="both", expand=True)
            
            text_widget = tk.Text(text_frame, wrap=tk.NONE, font=("Consolas", 9))
            text_widget.pack(fill="both", expand=True)
            text_widget.insert("1.0", file_info["content"])
            text_widget.config(state="disabled")
            
            # Add scrollbars
            v_scroll = ttk.Scrollbar(text_frame, orient="vertical", command=text_widget.yview)
            v_scroll.pack(side="right", fill="y")
            text_widget.configure(yscrollcommand=v_scroll.set)
            
            h_scroll = ttk.Scrollbar(text_frame, orient="horizontal", command=text_widget.xview)
            h_scroll.pack(side="bottom", fill="x")
            text_widget.configure(xscrollcommand=h_scroll.set)
            
    def save_files(self):
        """Save selected files with optional timestamps"""
        if not self.selected_files:
            messagebox.showwarning("No Files Selected", "Please select at least one file to save.")
            return
            
        save_dir = Path(self.dir_var.get())
        if not save_dir.exists():
            try:
                save_dir.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                messagebox.showerror("Directory Error", f"Could not create directory:\n{str(e)}")
                return
                
        saved_files = []
        errors = []
        
        for file_index in self.selected_files:
            file_info = self.extracted_files[file_index]
            original_filename = file_info["filename"]
            content = file_info["content"]
            
            # Apply timestamp if enabled
            save_filename = self.get_timestamped_filename(original_filename)
            
            try:
                file_path = save_dir / save_filename
                
                # Create subdirectories if needed
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
                # Save file
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                    
                saved_files.append(str(file_path))
                
            except Exception as e:
                errors.append(f"{save_filename}: {str(e)}")
                
        # Show results
        if saved_files:
            timestamp_note = " (with timestamps)" if self.add_timestamps.get() else ""
            
            if errors:
                message = f"Saved {len(saved_files)} files successfully{timestamp_note}.\n\nErrors:\n" + "\n".join(errors[:5])
                if len(errors) > 5:
                    message += f"\n... and {len(errors) - 5} more errors"
                messagebox.showwarning("Partial Success", message)
            else:
                messagebox.showinfo(
                    "Success", 
                    f"Successfully saved {len(saved_files)} files{timestamp_note} to:\n{save_dir}"
                )
                
            self.result = {
                "saved": True,
                "files_saved": saved_files,
                "directory": str(save_dir),
                "errors": errors,
                "timestamped": self.add_timestamps.get()
            }
        else:
            messagebox.showerror("Save Failed", "No files were saved successfully.")
            
        self.dialog.destroy()
        
    def cancel(self):
        """Cancel file saving"""
        self.result = {"saved": False, "files_saved": [], "directory": ""}
        self.dialog.destroy()
        
    def show(self) -> Dict[str, Any]:
        """Show dialog and return result"""
        if self.dialog:
            self.dialog.wait_window()
        return self.result


def show_file_save_dialog(parent, extracted_files: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    Show file save dialog for extracted code files
    
    Args:
        parent: Parent window
        extracted_files: List of {"filename": str, "content": str} dicts
        
    Returns:
        Dict with save results including timestamp info
    """
    dialog = FileSaveDialog(parent, extracted_files)
    return dialog.show()




def show_cost_confirmation(parent, cost_estimate: CostEstimate, 
                          message_preview: str = "", codebase_stats: Dict = None) -> bool:
    """
    Show cost confirmation dialog
    
    Returns:
        True if user confirmed, False if cancelled
    """
    dialog = CostConfirmationDialog(parent, cost_estimate, message_preview, codebase_stats)
    return dialog.show()