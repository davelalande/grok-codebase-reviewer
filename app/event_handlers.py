# app/event_handlers.py - Centralized Event Handling (UPDATED FOR RADIO BUTTONS)

"""
Centralized event handling for application
Handles all user interactions, panel events, and submission logic
UPDATED: Reads file request mode from preview panel's radio buttons
"""

from tkinter import messagebox
from typing import TYPE_CHECKING
from datetime import datetime
import hashlib

if TYPE_CHECKING:
    from app.app_controller import AppController


class EventHandlers:
    """
    Centralized event handling for the application
    Coordinates between UI panels and business logic
    """
    
    def __init__(self, app_controller: 'AppController'):
        """
        Initialize event handlers
        
        Args:
            app_controller: Reference to main application controller
        """
        self.app = app_controller
    
    def setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts"""
        root = self.app.root
        
        # F5 - Compile codebase
        root.bind('<F5>', lambda e: self.on_compile_request())
        
        # Ctrl+Return - Submit to Grok
        root.bind('<Control-Return>', lambda e: self.trigger_submit())
        
        # Ctrl+S - Save compiled codebase
        root.bind('<Control-s>', lambda e: self.save_compiled_codebase())
        
        # Ctrl+L - Open logs
        root.bind('<Control-l>', lambda e: self.app.menu_manager.open_logs_directory())
        
        # Ctrl+K - Clear conversation
        root.bind('<Control-k>', lambda e: self.app.menu_manager.clear_conversation())
    
    # File Panel Events
    
    def on_files_changed(self, file_count: int, char_count: int):
        """Handle file selection changes"""
        has_files = file_count > 0
        if self.app.preview_panel:
            self.app.preview_panel.set_compilation_enabled(has_files)
        
        self.app.window_manager.update_title(file_count, char_count)
        self.app.status_manager.update_file_stats(file_count, char_count)
        
        if has_files:
            self.app.status_manager.update_status(f"Selected {file_count} file(s)")
        else:
            self.app.status_manager.update_status("No files selected")
    
    def on_compilation_ready(self, compiled_content: str):
        """Handle successful codebase compilation"""
        self.app.compiled_codebase = compiled_content
        
        # Calculate and store hash
        self.app.last_codebase_hash = self.calculate_codebase_hash(compiled_content)
        
        # Log codebase compilation
        if self.app.file_panel:
            stats = self.app.file_panel.file_manager.get_statistics()
            self.app.submission_handler.logger.set_codebase_info(
                file_count=stats['file_count'],
                char_count=stats['total_chars']
            )
        
        # Update preview
        if self.app.preview_panel:
            self.app.preview_panel.update_codebase_preview(compiled_content)
        
        # Enable Grok submission
        if self.app.grok_panel:
            self.app.grok_panel.set_submission_enabled(True)
        
        # Update status
        lines = compiled_content.count('\n') + 1
        chars = len(compiled_content)
        self.app.status_manager.show_success(
            f"Codebase compiled: {lines:,} lines, {chars:,} characters"
        )
    
    def on_compile_request(self):
        """Handle request to compile codebase"""
        try:
            self.app.status_manager.update_status("Compiling codebase...")
            if self.app.file_panel:
                self.app.file_panel.compile_files()
        except Exception as e:
            self.app.status_manager.show_error(f"Compilation failed: {str(e)}")
            messagebox.showerror("Compilation Error", f"Failed to compile codebase:\n{str(e)}")
    
    # Preview Panel Events
    
    def on_template_changed(self, template_data: dict):
        """Handle template selection change"""
        # Template name for status
        template_name = template_data.get('name', 'Unknown')
        self.app.status_manager.show_success(f"Template changed: {template_name}")
    
    # Grok Panel Events
    
    def on_api_key_changed(self, api_key: str):
        """Handle API key changes"""
        if self.app.settings:
            self.app.settings.set_api_key(api_key)
        
        self.app.status_manager.update_api_status(api_key)
        self.app.status_manager.show_success("API key updated")
    
    def on_submit_request(self, message: str, model: str, _ignored_request_files: bool):
        """
        Handle submission request from Grok panel
        
        UPDATED: Now reads file request mode from preview panel's radio buttons
        
        Args:
            message: User message/prompt (will be replaced by preview panel's full prompt)
            model: Selected model ID
            _ignored_request_files: Ignored (kept for backward compatibility)
        """
        # Check for duplicate submission FIRST
        if not self.check_for_duplicate_submission():
            return
        
        # Get full prompt from preview panel (includes file request instructions based on radio selection)
        if not self.app.preview_panel:
            messagebox.showerror("Error", "Preview panel not available.")
            return
        
        full_prompt = self.app.preview_panel.get_full_prompt()
        
        # Get file request mode from preview panel
        file_request_mode = self.app.preview_panel.get_file_request_mode()
        request_files = file_request_mode in ["code_only", "code_todo"]  # Convert to boolean for handler
        
        # Validate
        is_valid, error_msg = self.app.submission_handler.validate_submission(
            self.app.compiled_codebase, full_prompt, model
        )
        
        if not is_valid:
            messagebox.showwarning("Validation Error", error_msg)
            self.app.status_manager.show_error(f"Validation error: {error_msg}")
            return
        
        # Update status
        self.app.status_manager.update_status("Calculating costs...")
        
        # Calculate costs
        cost_estimate = self.app.submission_handler.calculate_costs(
            self.app.compiled_codebase, full_prompt, model
        )
        
        if not cost_estimate:
            messagebox.showerror("Error", "Failed to calculate costs.")
            self.app.status_manager.show_error("Cost calculation failed")
            return
        
        # Get codebase stats
        codebase_stats = {}
        if self.app.file_panel:
            stats = self.app.file_panel.file_manager.get_statistics()
            codebase_stats = {
                "file_count": stats["file_count"],
                "total_chars": stats["total_chars"],
                "extensions": stats["extensions"]
            }
        
        # Update status
        self.app.status_manager.update_status(f"Estimated cost: ${cost_estimate.total_cost:.6f}")
        
        # Show cost confirmation
        confirmed = self.app.submission_handler.show_cost_dialog(
            parent=self.app.root,
            cost_estimate=cost_estimate,
            message=full_prompt,
            codebase_stats=codebase_stats
        )
        
        if not confirmed:
            self.app.status_manager.show_warning("Submission cancelled by user")
            return
        
        # Mark this submission
        self.mark_submission()
        
        # Add status message
        if self.app.grok_panel:
            mode_desc = {
                "standard": "standard response",
                "code_only": "code files only",
                "code_todo": "code files + todo list"
            }.get(file_request_mode, "unknown mode")
            self.app.grok_panel.add_message("system", f"Submitting to {model} ({mode_desc})...")
        
        # Update status
        self.app.status_manager.update_status(f"Submitting to {model}...")
        
        # Submit asynchronously
        self.app.submission_handler.submit_async(
            codebase=self.app.compiled_codebase,
            message=full_prompt,
            model=model,
            request_files=request_files
        )
    
    def on_submission_progress(self, progress: float, message: str):
        """Handle progress updates from submission"""
        self.app.root.after(0, lambda: self._update_progress_ui(progress, message))
    
    def _update_progress_ui(self, progress: float, message: str):
        """Update UI with progress"""
        self.app.status_manager.show_progress(message, progress)
        
        if self.app.grok_panel:
            if progress >= 0.3 and "Sending" in message:
                self.app.grok_panel.add_message("system", "📡 Request sent, awaiting response...")
    
    def on_submission_complete(self, result):
        """Handle submission completion"""
        self.app.root.after(0, lambda: self._handle_submission_result(result))
    
    def _handle_submission_result(self, result):
        """Handle submission result"""
        if result.success:
            # Process success
            processed = self.app.response_handler.process_success(result)
            
            # Format for display
            messages = self.app.response_handler.format_for_display(processed)
            
            # Add messages to UI
            if self.app.grok_panel:
                for msg in messages:
                    msg_type = msg["type"]
                    content = msg["content"]
                    cost = msg["metadata"].get("cost", 0) if "cost" in msg["metadata"] else None
                    extracted_files = result.extracted_files if msg_type == "assistant" else None
                    
                    self.app.grok_panel.add_message(msg_type, content, cost=cost, extracted_files=extracted_files)
            
            # Update status
            self.app.status_manager.show_success(
                f"Response received (Cost: ${result.cost:.6f})"
            )
        else:
            # Process error
            processed = self.app.response_handler.process_error(result)
            
            # Format for display
            messages = self.app.response_handler.format_for_display(processed)
            
            # Add error message to UI
            if self.app.grok_panel:
                for msg in messages:
                    self.app.grok_panel.add_message(msg["type"], msg["content"])
            
            # Update status
            self.app.status_manager.show_error(f"Submission failed: {result.error}")
    
    # Duplicate Detection
    
    def calculate_codebase_hash(self, content: str) -> str:
        """Calculate SHA-256 hash of codebase content"""
        return hashlib.sha256(content.encode('utf-8')).hexdigest()
    
    def check_for_duplicate_submission(self) -> bool:
        """Check if current codebase matches last submission"""
        current_hash = self.calculate_codebase_hash(self.app.compiled_codebase)
        
        if current_hash == self.app.last_submission_hash:
            result = messagebox.askyesno(
                "Duplicate Submission Detected",
                "⚠️ You're about to submit the same codebase again.\n\n"
                f"Last submission: {self.app.last_submission_time.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                "This will cost money and may not provide new insights.\n\n"
                "Proceed anyway?",
                icon="warning",
                default="no"
            )
            
            if not result:
                self.app.status_manager.show_warning("Submission cancelled - duplicate codebase")
                return False
        
        return True
    
    def mark_submission(self):
        """Mark current codebase as submitted"""
        self.app.last_submission_hash = self.calculate_codebase_hash(self.app.compiled_codebase)
        self.app.last_submission_time = datetime.now()
        
        self.app.status_manager.update_status(
            f"Submitted at {self.app.last_submission_time.strftime('%H:%M:%S')}"
        )
    
    # Helper Methods
    
    def trigger_submit(self):
        """Trigger submission via keyboard shortcut"""
        if self.app.grok_panel and hasattr(self.app.grok_panel, 'submit_btn'):
            state = self.app.grok_panel.submit_btn['state']
            if state == 'normal':
                self.app.grok_panel.submit_request()
    
    def save_compiled_codebase(self):
        """Save compiled codebase via keyboard shortcut"""
        if self.app.preview_panel and hasattr(self.app.preview_panel, 'save_to_file'):
            if self.app.compiled_codebase:
                self.app.preview_panel.save_to_file()