# ui/grok_panel.py - API Configuration, Model Selection, Response Display (CHECKBOX REMOVED)

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Optional, Dict, Any
import os

try:
    import ttkbootstrap as ttk_bs
    from ttkbootstrap.constants import *
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    BOOTSTRAP_AVAILABLE = False

from config.settings import Settings
from core.cost_calculator import CostCalculator, ModelType
from utils.threading_utils import get_thread_manager


class GrokPanel(ttk.Frame):
    """
    Grok panel for API configuration, model selection, and response display.
    Handles submission to Grok API and displays conversation history.
    
    UPDATED: Removed "Request corrected files" checkbox (now in preview panel)
    """
    
    def __init__(self, parent, settings: Settings = None, 
                 on_submit_request: Callable = None, on_api_key_changed: Callable = None):
        super().__init__(parent)
        
        self.settings = settings
        self.on_submit_request = on_submit_request
        self.on_api_key_changed = on_api_key_changed
        self.cost_calculator = CostCalculator()
        self.thread_manager = get_thread_manager()
        
        # State
        self.submission_enabled = False
        self.codebase_getter: Optional[Callable] = None
        self.conversation_history = []
        self.last_extracted_files = []
        
        # UI Variables
        self.model_var = tk.StringVar()
        self.api_key_var = tk.StringVar()
        
        self.setup_ui()
        self.load_settings()
    
    def setup_ui(self):
        """Create the Grok panel UI"""
        # Configure grid weights
        self.grid_rowconfigure(3, weight=1)  # Response area takes most space
        self.grid_columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(self, text="🤖 Grok Configuration", font=("", 11, "bold"))
        title_label.grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        # Configuration frame
        config_frame = ttk.LabelFrame(self, text="API Configuration", padding=10)
        config_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        config_frame.grid_columnconfigure(1, weight=1)
        
        # Model selection
        ttk.Label(config_frame, text="Model:").grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.model_combo = ttk.Combobox(
            config_frame,
            textvariable=self.model_var,
            state="readonly",
            width=25
        )
        self.model_combo.grid(row=0, column=1, sticky="ew", pady=(0, 5), padx=(10, 0))
        self.model_combo.bind("<<ComboboxSelected>>", self.on_model_changed)
        
        # Load models
        self.load_models()
        
        # API Key configuration
        ttk.Label(config_frame, text="API Key:").grid(row=1, column=0, sticky="w", pady=(0, 5))
        
        key_frame = ttk.Frame(config_frame)
        key_frame.grid(row=1, column=1, sticky="ew", pady=(0, 5), padx=(10, 0))
        key_frame.grid_columnconfigure(0, weight=1)
        
        self.api_key_entry = ttk.Entry(
            key_frame,
            textvariable=self.api_key_var,
            show="*",
            width=30
        )
        self.api_key_entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.api_key_entry.bind('<KeyRelease>', self.on_api_key_changed_event)
        
        # Show/Hide API key button
        self.show_key_var = tk.BooleanVar()
        self.show_key_check = ttk.Checkbutton(
            key_frame,
            text="Show",
            variable=self.show_key_var,
            command=self.toggle_api_key_visibility
        )
        self.show_key_check.grid(row=0, column=1)
        
        # API Key status
        self.api_status_label = ttk.Label(config_frame, text="", foreground="gray")
        self.api_status_label.grid(row=2, column=1, sticky="w", padx=(10, 0))
        
        # Model info display
        self.model_info_label = ttk.Label(config_frame, text="", foreground="gray")
        self.model_info_label.grid(row=3, column=1, sticky="w", padx=(10, 0))
        
        # Submit frame (REMOVED checkbox - now in preview panel)
        submit_frame = ttk.Frame(self)
        submit_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        submit_frame.grid_columnconfigure(0, weight=1)
        
        # Submit button
        if BOOTSTRAP_AVAILABLE:
            self.submit_btn = ttk_bs.Button(
                submit_frame,
                text="🚀 Submit to Grok",
                command=self.submit_request,
                bootstyle=SUCCESS,
                state="disabled"
            )
        else:
            self.submit_btn = ttk.Button(
                submit_frame,
                text="🚀 Submit to Grok",
                command=self.submit_request,
                state="disabled"
            )
        self.submit_btn.grid(row=0, column=0, sticky="ew")
        
        # Response frame
        response_frame = ttk.LabelFrame(self, text="Response & Conversation", padding=10)
        response_frame.grid(row=3, column=0, sticky="nsew", pady=(0, 5))
        response_frame.grid_rowconfigure(0, weight=1)
        response_frame.grid_columnconfigure(0, weight=1)
        
        # Response text area with scrollbar
        text_frame = ttk.Frame(response_frame)
        text_frame.grid(row=0, column=0, sticky="nsew")
        text_frame.grid_rowconfigure(0, weight=1)
        text_frame.grid_columnconfigure(0, weight=1)
        
        self.response_text = tk.Text(
            text_frame,
            wrap=tk.WORD,
            font=("Consolas", 9) if os.name == 'nt' else ("Monaco", 9),
            state="disabled"
        )
        self.response_text.grid(row=0, column=0, sticky="nsew")
        
        # Configure text tags
        self.response_text.tag_configure("user", foreground="#0066cc", font=("", 9, "bold"))
        self.response_text.tag_configure("assistant", foreground="#009900")
        self.response_text.tag_configure("system", foreground="#666666", font=("", 8, "italic"))
        self.response_text.tag_configure("error", foreground="#cc0000")
        self.response_text.tag_configure("cost", foreground="#8B4513", font=("", 8))
        
        # Scrollbar
        response_scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=self.response_text.yview)
        response_scrollbar.grid(row=0, column=1, sticky="ns")
        self.response_text.configure(yscrollcommand=response_scrollbar.set)
        
        # Response controls
        controls_frame = ttk.Frame(response_frame)
        controls_frame.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        controls_frame.grid_columnconfigure(2, weight=1)
        
        # Copy button
        if BOOTSTRAP_AVAILABLE:
            self.copy_btn = ttk_bs.Button(
                controls_frame,
                text="📋 Copy Response",
                command=self.copy_response,
                bootstyle=INFO,
                width=18  # FIXED: Wider to fit full text
            )
        else:
            self.copy_btn = ttk.Button(
                controls_frame,
                text="📋 Copy Response",
                command=self.copy_response,
                width=18
            )
        self.copy_btn.grid(row=0, column=0, padx=(0, 5))
        
        # Save files button
        if BOOTSTRAP_AVAILABLE:
            self.save_conv_btn = ttk_bs.Button(
                controls_frame,
                text="💾 Save Files",
                command=self.save_extracted_files,
                bootstyle=INFO,
                width=12,
                state="disabled"
            )
        else:
            self.save_conv_btn = ttk.Button(
                controls_frame,
                text="💾 Save Files",
                command=self.save_extracted_files,
                width=12,
                state="disabled"
            )
        self.save_conv_btn.grid(row=0, column=1, padx=(0, 5))
        
        # Response stats
        self.response_stats_label = ttk.Label(controls_frame, text="Ready for submission")
        self.response_stats_label.grid(row=0, column=2, sticky="w", padx=(10, 0))
        
        # Clear conversation button
        if BOOTSTRAP_AVAILABLE:
            self.clear_conv_btn = ttk_bs.Button(
                controls_frame,
                text="🗑️ Clear",
                command=self.clear_conversation,
                bootstyle=WARNING,
                width=10
            )
        else:
            self.clear_conv_btn = ttk.Button(
                controls_frame,
                text="🗑️ Clear",
                command=self.clear_conversation,
                width=10
            )
        self.clear_conv_btn.grid(row=0, column=3, padx=(5, 0))
    
    def load_models(self):
        """Load available models into the dropdown"""
        models = self.cost_calculator.get_all_models()
        
        model_options = []
        self.model_id_map = {}
        
        for model in models:
            context_str = f"{model.context_window // 1000}K" if model.context_window < 1_000_000 else f"{model.context_window // 1_000_000}M"
            reasoning_str = " (Reasoning)" if model.supports_reasoning else ""
            display_text = f"{model.model_id} - {context_str}{reasoning_str}"
            model_options.append(display_text)
            self.model_id_map[display_text] = model.model_id
            
        self.model_combo['values'] = model_options
        
        # Set default model
        default_model = self.settings.get_default_model() if self.settings else "grok-code-fast-1"
        for display_text, model_id in self.model_id_map.items():
            if model_id == default_model:
                self.model_var.set(display_text)
                break
    
    def load_settings(self):
        """Load settings into the UI"""
        if not self.settings:
            return
            
        # Load API key
        api_key = self.settings.get_api_key()
        self.api_key_var.set(api_key)
        self.update_api_status()
    
    def on_model_changed(self, event=None):
        """Handle model selection change"""
        selected_display = self.model_var.get()
        model_id = self.model_id_map.get(selected_display)
        
        if model_id:
            model_info = self.cost_calculator.get_model_info(model_id)
            if model_info:
                info_text = f"Input: ${model_info.input_price_per_million:.2f}/M, Output: ${model_info.output_price_per_million:.2f}/M"
                if model_info.supports_reasoning:
                    info_text += f", Reasoning: ${model_info.reasoning_price_per_million:.2f}/M"
                self.model_info_label.config(text=info_text)
                
            if self.settings:
                self.settings.set_default_model(model_id)
    
    def on_api_key_changed_event(self, event=None):
        """Handle API key change"""
        api_key = self.api_key_var.get()
        
        if self.on_api_key_changed:
            self.on_api_key_changed(api_key)
            
        self.update_api_status()
        self.update_submit_button_state()
    
    def toggle_api_key_visibility(self):
        """Toggle API key visibility"""
        if self.show_key_var.get():
            self.api_key_entry.config(show="")
        else:
            self.api_key_entry.config(show="*")
    
    def update_api_status(self):
        """Update API key status display"""
        api_key = self.api_key_var.get()
        
        if not api_key:
            self.api_status_label.config(text="No API key set", foreground="red")
        elif len(api_key) < 10:
            self.api_status_label.config(text="API key too short", foreground="orange")
        else:
            self.api_status_label.config(text="API key configured", foreground="green")
    
    def set_submission_enabled(self, enabled: bool):
        """Enable or disable submission"""
        self.submission_enabled = enabled
        self.update_submit_button_state()
    
    def set_codebase_getter(self, getter: Callable):
        """Set function to get compiled codebase"""
        self.codebase_getter = getter
    
    def update_submit_button_state(self):
        """Update submit button state"""
        api_key = self.api_key_var.get()
        has_api_key = len(api_key) >= 10
        
        enabled = self.submission_enabled and has_api_key
        state = "normal" if enabled else "disabled"
        self.submit_btn.config(state=state)
    
    def submit_request(self):
        """Submit request to Grok API"""
        if not self.submission_enabled:
            messagebox.showwarning("No Codebase", "Please compile your codebase first.")
            return
            
        api_key = self.api_key_var.get()
        if len(api_key) < 10:
            messagebox.showwarning("Invalid API Key", "Please enter a valid Grok API key.")
            return
            
        model_display = self.model_var.get()
        model_id = self.model_id_map.get(model_display)
        if not model_id:
            messagebox.showwarning("No Model", "Please select a model.")
            return
            
        # Call the submission handler (will read request_files from preview panel now)
        if self.on_submit_request:
            self.add_message("system", f"Preparing submission to {model_id}...")
            
            try:
                # Note: on_submit_request will get request_files from preview panel
                self.on_submit_request("sample message", model_id, False)  # request_files read from preview panel
            except Exception as e:
                self.add_message("error", f"Submission failed: {str(e)}")
    
    def add_message(self, message_type: str, content: str, cost: float = None, extracted_files: list = None):
        """Add a message to the conversation display"""
        self.response_text.config(state="normal")
        
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Format message based on type
        if message_type == "user":
            prefix = f"[{timestamp}] You: "
        elif message_type == "assistant":
            prefix = f"[{timestamp}] Grok: "
        elif message_type == "system":
            prefix = f"[{timestamp}] System: "
        elif message_type == "error":
            prefix = f"[{timestamp}] Error: "
        else:
            prefix = f"[{timestamp}] "
            
        # Insert message
        self.response_text.insert(tk.END, prefix, message_type)
        self.response_text.insert(tk.END, content + "\n\n")
        
        # Add cost if provided
        if cost is not None:
            cost_text = f"Cost: ${cost:.6f}\n\n"
            self.response_text.insert(tk.END, cost_text, "cost")
        
        # Handle extracted files
        if extracted_files:
            self.last_extracted_files = extracted_files
            self.save_conv_btn.config(state="normal")
            file_count = len(extracted_files)
            files_text = f"📁 {file_count} file(s) extracted - Click 'Save Files' to download\n\n"
            self.response_text.insert(tk.END, files_text, "system")
            
        # Scroll to bottom
        self.response_text.see(tk.END)
        self.response_text.config(state="disabled")
        
        # Update conversation history
        self.conversation_history.append({
            "type": message_type,
            "content": content,
            "timestamp": timestamp,
            "cost": cost,
            "extracted_files": len(extracted_files) if extracted_files else 0
        })
    
    def copy_response(self):
        """Copy entire conversation to clipboard"""
        try:
            content = self.response_text.get("1.0", tk.END).strip()
            
            if not content:
                messagebox.showinfo("No Content", "No conversation to copy yet.")
                return
            
            self.clipboard_clear()
            self.clipboard_append(content)
            self.update()
            
            messagebox.showinfo(
                "✅ Copied!",
                f"Conversation copied to clipboard.\n\n"
                f"📊 {len(content):,} characters copied"
            )
            
        except Exception as e:
            messagebox.showerror("Copy Failed", f"Failed to copy to clipboard:\n{str(e)}")
    
    def save_extracted_files(self):
        """Save extracted files from Grok response"""
        if not hasattr(self, 'last_extracted_files') or not self.last_extracted_files:
            messagebox.showinfo(
                "No Files to Save", 
                "No code files were extracted from the last response.\n\n"
                "To get corrected files:\n"
                "1. Select a response type in the Preview panel\n"
                "2. Ask Grok to provide corrected code\n"
                "3. Grok will return code in formatted blocks"
            )
            return
        
        from ui.dialogs.dialogs import show_file_save_dialog
        
        files_for_dialog = [
            {"filename": f.filename, "content": f.content}
            for f in self.last_extracted_files
        ]
        
        result = show_file_save_dialog(self, files_for_dialog)
        
        if result["saved"]:
            saved_count = len(result["files_saved"])
            messagebox.showinfo(
                "Files Saved",
                f"Successfully saved {saved_count} file(s) to:\n{result['directory']}"
            )
            self.save_conv_btn.config(state="disabled")
    
    def clear_conversation(self):
        """Clear the conversation history"""
        if self.conversation_history:
            result = messagebox.askyesno("Clear Conversation", "Clear all conversation history?")
            if result:
                self.response_text.config(state="normal")
                self.response_text.delete("1.0", tk.END)
                self.response_text.config(state="disabled")
                self.conversation_history.clear()
                self.response_stats_label.config(text="Ready for submission")
                self.save_conv_btn.config(state="disabled")
    
    def shutdown(self):
        """Shutdown the panel"""
        try:
            self.thread_manager.cancel_all_tasks()
        except Exception:
            pass