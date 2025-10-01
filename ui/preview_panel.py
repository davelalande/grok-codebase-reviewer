# ui/preview_panel.py - Message Input, Codebase Preview, Templates (WITH RADIO BUTTONS)

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Callable, Optional, Dict, Any
from pathlib import Path
import datetime
import os

try:
    import ttkbootstrap as ttk_bs
    from ttkbootstrap.constants import *
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    BOOTSTRAP_AVAILABLE = False

from config.templates import get_template_manager, PromptTemplate
from core.file_manager import FileManager


class PreviewPanel(ttk.Frame):
    """
    Preview panel for message input, template selection, and codebase preview.
    Features split view with custom prompt at top and compiled codebase below.
    """
    
    def __init__(self, parent, on_compile_request: Callable = None, on_template_changed: Callable = None):
        super().__init__(parent)
        
        self.on_compile_request = on_compile_request
        self.on_template_changed = on_template_changed
        self.file_manager: Optional[FileManager] = None
        
        # Template manager
        self.template_manager = get_template_manager()
        
        # State
        self.current_template_id = "custom"
        
        # NEW: Radio button variable for file request mode
        self.file_request_mode = tk.StringVar(value="standard")  # Default: standard response
        
        self.compilation_enabled = False
        self.compiled_content = ""
        
        self.setup_ui()
        
    def setup_ui(self):
        """Create the preview panel UI"""
        # Configure grid weights
        self.grid_rowconfigure(2, weight=1)  # Message area
        self.grid_rowconfigure(4, weight=2)  # Codebase preview area
        self.grid_columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(self, text="💬 Message & Preview", font=("", 11, "bold"))
        title_label.grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        # Template selection frame
        template_frame = ttk.LabelFrame(self, text="Template & Response Type", padding=10)
        template_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        template_frame.grid_columnconfigure(1, weight=1)
        
        # Template dropdown
        ttk.Label(template_frame, text="Template:").grid(row=0, column=0, sticky="w", padx=(0, 10))
        
        self.template_var = tk.StringVar()
        self.template_combo = ttk.Combobox(
            template_frame, 
            textvariable=self.template_var,
            state="readonly",
            width=30
        )
        self.template_combo.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.template_combo.bind("<<ComboboxSelected>>", self.on_template_selected)
        
        # Load templates
        self.load_templates()
        
        # NEW: Radio buttons for file request mode
        ttk.Label(template_frame, text="Response Type:").grid(row=1, column=0, sticky="nw", padx=(0, 10), pady=(10, 0))
        
        radio_frame = ttk.Frame(template_frame)
        radio_frame.grid(row=1, column=1, sticky="w", pady=(10, 0))
        
        # Radio button 1: Standard Response (default)
        self.standard_radio = ttk.Radiobutton(
            radio_frame,
            text="⚪ Standard Response",
            variable=self.file_request_mode,
            value="standard"
        )
        self.standard_radio.pack(anchor="w", pady=(0, 3))
        
        # Radio button 2: Code Files Only
        self.code_only_radio = ttk.Radiobutton(
            radio_frame,
            text="📝 Code Files Only",
            variable=self.file_request_mode,
            value="code_only"
        )
        self.code_only_radio.pack(anchor="w", pady=(0, 3))
        
        # Radio button 3: Code Files + Todo List
        self.code_todo_radio = ttk.Radiobutton(
            radio_frame,
            text="📋 Code Files + Todo List",
            variable=self.file_request_mode,
            value="code_todo"
        )
        self.code_todo_radio.pack(anchor="w")
        
        # Message input area
        message_frame = ttk.LabelFrame(self, text="Your Message/Prompt", padding=10)
        message_frame.grid(row=2, column=0, sticky="nsew", pady=(0, 10))
        message_frame.grid_rowconfigure(0, weight=1)
        message_frame.grid_columnconfigure(0, weight=1)
        
        # Message text area with scrollbar
        text_frame = ttk.Frame(message_frame)
        text_frame.grid(row=0, column=0, sticky="nsew")
        text_frame.grid_rowconfigure(0, weight=1)
        text_frame.grid_columnconfigure(0, weight=1)
        
        self.message_text = tk.Text(
            text_frame,
            wrap=tk.WORD,
            height=6,
            font=("Consolas", 10) if os.name == 'nt' else ("Monaco", 10),
            undo=True,
            maxundo=20
        )
        self.message_text.grid(row=0, column=0, sticky="nsew")
        
        # Scrollbar for message text
        message_scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=self.message_text.yview)
        message_scrollbar.grid(row=0, column=1, sticky="ns")
        self.message_text.configure(yscrollcommand=message_scrollbar.set)
        
        # Character count label
        self.char_count_label = ttk.Label(message_frame, text="Characters: 0")
        self.char_count_label.grid(row=1, column=0, sticky="w", pady=(5, 0))
        
        # Bind text change events
        self.message_text.bind('<KeyRelease>', self.update_char_count)
        self.message_text.bind('<Button-1>', self.update_char_count)
        
        # Compile button
        if BOOTSTRAP_AVAILABLE:
            self.compile_btn = ttk_bs.Button(
                self,
                text="⚙️ Compile Codebase",
                command=self.request_compilation,
                bootstyle=SUCCESS,
                state="disabled"
            )
        else:
            self.compile_btn = ttk.Button(
                self,
                text="⚙️ Compile Codebase", 
                command=self.request_compilation,
                state="disabled"
            )
        self.compile_btn.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        
        # Codebase preview area
        preview_frame = ttk.LabelFrame(self, text="Compiled Codebase Preview", padding=10)
        preview_frame.grid(row=4, column=0, sticky="nsew")
        preview_frame.grid_rowconfigure(0, weight=1)
        preview_frame.grid_columnconfigure(0, weight=1)
        
        # Preview text area with scrollbar
        preview_text_frame = ttk.Frame(preview_frame)
        preview_text_frame.grid(row=0, column=0, sticky="nsew")
        preview_text_frame.grid_rowconfigure(0, weight=1)
        preview_text_frame.grid_columnconfigure(0, weight=1)
        
        self.preview_text = tk.Text(
            preview_text_frame,
            wrap=tk.NONE,
            font=("Consolas", 9) if os.name == 'nt' else ("Monaco", 9),
            state="disabled",
            bg="#f8f9fa" if not BOOTSTRAP_AVAILABLE else None
        )
        self.preview_text.grid(row=0, column=0, sticky="nsew")
        
        # Scrollbars for preview
        preview_v_scrollbar = ttk.Scrollbar(preview_text_frame, orient="vertical", command=self.preview_text.yview)
        preview_v_scrollbar.grid(row=0, column=1, sticky="ns")
        self.preview_text.configure(yscrollcommand=preview_v_scrollbar.set)
        
        preview_h_scrollbar = ttk.Scrollbar(preview_text_frame, orient="horizontal", command=self.preview_text.xview)
        preview_h_scrollbar.grid(row=1, column=0, sticky="ew")
        self.preview_text.configure(xscrollcommand=preview_h_scrollbar.set)
        
        # Control buttons below preview
        preview_controls = ttk.Frame(preview_frame)
        preview_controls.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        
        # Copy to Clipboard button
        if BOOTSTRAP_AVAILABLE:
            self.copy_btn = ttk_bs.Button(
                preview_controls,
                text="📋 Copy to Clipboard",
                command=self.copy_to_clipboard,
                bootstyle=INFO
            )
        else:
            self.copy_btn = ttk.Button(
                preview_controls,
                text="📋 Copy to Clipboard",
                command=self.copy_to_clipboard
            )
        self.copy_btn.pack(side="left", padx=(0, 5))
        
        # Save to File button
        if BOOTSTRAP_AVAILABLE:
            self.save_btn = ttk_bs.Button(
                preview_controls,
                text="💾 Save to File",
                command=self.save_to_file,
                bootstyle=SUCCESS
            )
        else:
            self.save_btn = ttk.Button(
                preview_controls,
                text="💾 Save to File",
                command=self.save_to_file
            )
        self.save_btn.pack(side="left", padx=(0, 5))
        
        # Initially disable until codebase is compiled
        self.copy_btn.config(state="disabled")
        self.save_btn.config(state="disabled")
        
        # Preview stats
        self.preview_stats_label = ttk.Label(preview_frame, text="No codebase compiled yet")
        self.preview_stats_label.grid(row=2, column=0, sticky="w", pady=(5, 0))
        
    def load_templates(self):
        """Load templates into the dropdown"""
        template_list = self.template_manager.get_template_list()
        
        # Format for display: "Name - Description"
        template_options = []
        self.template_id_map = {}
        
        for template_id, name, description in template_list:
            display_text = f"{name} - {description}"
            template_options.append(display_text)
            self.template_id_map[display_text] = template_id
            
        self.template_combo['values'] = template_options
        
        # Set default to custom
        custom_option = next(opt for opt in template_options if opt.startswith("Custom"))
        self.template_var.set(custom_option)
        self.current_template_id = "custom"
        
    def on_template_selected(self, event=None):
        """Handle template selection"""
        selected_display = self.template_var.get()
        template_id = self.template_id_map.get(selected_display)
        
        if not template_id:
            return
            
        self.current_template_id = template_id
        template = self.template_manager.get_template(template_id)
        
        # Update message text
        current_text = self.message_text.get("1.0", tk.END).strip()
        
        if template_id == "custom":
            # Custom template - clear the text
            self.message_text.delete("1.0", tk.END)
        elif not current_text or current_text == self.get_previous_template_text():
            # No current text or it's from a previous template
            self.message_text.delete("1.0", tk.END)
            self.message_text.insert("1.0", template.prompt)
        else:
            # User has custom text - ask if they want to replace it
            result = messagebox.askyesno(
                "Replace Message?",
                f"Replace your current message with the '{template.name}' template?",
                default="no"
            )
            if result:
                self.message_text.delete("1.0", tk.END)
                self.message_text.insert("1.0", template.prompt)
                
        # NEW: Update radio button based on template's request_files preference
        if template.request_files:
            self.file_request_mode.set("code_only")  # Default to code files if template wants files
        else:
            self.file_request_mode.set("standard")
        
        # Notify listeners
        if self.on_template_changed:
            template_data = {
                "template_id": template_id,
                "name": template.name,
                "request_files": template.request_files,
                "model_preference": template.model_preference
            }
            self.on_template_changed(template_data)
            
        self.update_char_count()
        
    def get_previous_template_text(self) -> str:
        """Get the text of the previously selected template"""
        if hasattr(self, '_last_template_text'):
            return self._last_template_text
        return ""
        
    def update_char_count(self, event=None):
        """Update character count display"""
        text = self.message_text.get("1.0", tk.END)
        char_count = len(text.strip())
        self.char_count_label.config(text=f"Characters: {char_count:,}")
        
    def get_message(self) -> str:
        """Get the current message text"""
        return self.message_text.get("1.0", tk.END).strip()
        
    def set_message(self, message: str):
        """Set the message text"""
        self.message_text.delete("1.0", tk.END)
        self.message_text.insert("1.0", message)
        self.update_char_count()
        
    def get_request_files(self) -> bool:
        """Get whether files should be requested (for backward compatibility)"""
        # Returns True if either code_only or code_todo is selected
        mode = self.file_request_mode.get()
        return mode in ["code_only", "code_todo"]
        
    def get_file_request_mode(self) -> str:
        """Get the current file request mode (standard, code_only, code_todo)"""
        return self.file_request_mode.get()
        
    def set_file_request_mode(self, mode: str):
        """Set the file request mode"""
        if mode in ["standard", "code_only", "code_todo"]:
            self.file_request_mode.set(mode)
        
    def get_current_template(self) -> PromptTemplate:
        """Get the currently selected template"""
        return self.template_manager.get_template(self.current_template_id)
        
    def get_full_prompt(self) -> str:
        """
        Get the complete prompt including file request instructions based on radio button selection
        """
        message = self.get_message()
        mode = self.file_request_mode.get()
        
        # Base message
        if self.current_template_id != "custom":
            # Using a template - get base prompt
            template = self.get_current_template()
            base_message = template.prompt
        else:
            # Custom message
            base_message = message
        
        # Add suffix based on mode
        if mode == "standard":
            # No additional instructions
            return base_message
            
        elif mode == "code_only":
            # Request formatted code files only
            code_only_suffix = """

IMPORTANT: When suggesting changes, provide complete, corrected files wrapped in markdown code blocks. Each file MUST use this EXACT format:

```python
# tools/json_to_chart/cli.py
import argparse

def main():
    # Your code here
    pass
```

```javascript
// config.js
const config = {
    debug: true
};
```

CRITICAL FORMATTING RULES:
1. Start with triple backticks (```) followed immediately by language name (python, javascript, etc)
2. Next line: filename comment (# for Python, // for JavaScript, etc)
3. Your code
4. End with closing triple backticks (```)
5. Do NOT paste raw code without the markdown wrapper

Only include files that need changes. Format code with proper indentation and include all necessary imports."""
            return base_message + code_only_suffix
            
        elif mode == "code_todo":
            # Request code files + implementation checklist
            code_todo_suffix = """

IMPORTANT: Please provide TWO things:

1. **Complete, corrected files** - Each file MUST be wrapped in markdown code blocks with triple backticks and language, like this:

```python
# ui/dialogs/welcome_dialog.py
import tkinter as tk
from tkinter import ttk

def show_welcome_dialog(parent):
    # Your code here
    pass
```

```python
# config/settings.py
class Settings:
    def __init__(self):
        pass
```

2. **Implementation Checklist** - After all code files, provide a detailed todo list:

**Implementation Checklist:**
- [ ] Step 1: Brief description
- [ ] Step 2: Brief description
- [ ] Step 3: Brief description

CRITICAL: Every code file MUST start with triple backticks (```) followed by the language name (python, javascript, etc), then the filename comment, then the code, then closing triple backticks (```). Do NOT just paste raw code without the markdown code block wrapper."""
            return base_message + code_todo_suffix
            
        else:
            # Fallback to standard
            return base_message
            
    def set_compilation_enabled(self, enabled: bool):
        """Enable or disable the compilation button"""
        self.compilation_enabled = enabled
        state = "normal" if enabled else "disabled"
        self.compile_btn.config(state=state)
        
    def request_compilation(self):
        """Request codebase compilation"""
        if self.on_compile_request and self.compilation_enabled:
            self.on_compile_request()
            
    def update_codebase_preview(self, compiled_content: str):
        """Update the codebase preview area"""
        self.compiled_content = compiled_content
        
        # Enable text widget for updating
        self.preview_text.config(state="normal")
        
        # Clear and insert new content
        self.preview_text.delete("1.0", tk.END)
        self.preview_text.insert("1.0", compiled_content)
        
        # Disable text widget to prevent editing
        self.preview_text.config(state="disabled")
        
        # Update stats and button states
        if compiled_content:
            lines = compiled_content.count('\n') + 1
            chars = len(compiled_content)
            self.preview_stats_label.config(
                text=f"Preview: {lines:,} lines, {chars:,} characters"
            )
            # Enable copy/save buttons
            self.copy_btn.config(state="normal")
            self.save_btn.config(state="normal")
        else:
            self.preview_stats_label.config(text="No codebase compiled yet")
            # Disable copy/save buttons
            self.copy_btn.config(state="disabled")
            self.save_btn.config(state="disabled")
    
    def copy_to_clipboard(self):
        """Copy compiled codebase to clipboard"""
        if not self.compiled_content:
            messagebox.showwarning("No Content", "Please compile codebase first.")
            return
        
        try:
            self.clipboard_clear()
            self.clipboard_append(self.compiled_content)
            self.update()
            
            chars = len(self.compiled_content)
            lines = self.compiled_content.count('\n') + 1
            
            messagebox.showinfo(
                "✅ Copied!", 
                f"Compiled codebase copied to clipboard.\n\n"
                f"📊 {lines:,} lines, {chars:,} characters\n\n"
                f"You can now paste this into:\n"
                f"• Claude.ai\n"
                f"• ChatGPT\n"
                f"• Any other LLM or text editor"
            )
        except Exception as e:
            messagebox.showerror("Copy Failed", f"Failed to copy to clipboard:\n{str(e)}")

    def save_to_file(self):
        """Save compiled codebase to a file"""
        if not self.compiled_content:
            messagebox.showwarning("No Content", "Please compile codebase first.")
            return
        
        # Suggest filename with timestamp
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        default_filename = f"compiled_codebase_{timestamp}.txt"
        
        file_path = filedialog.asksaveasfilename(
            title="Save Compiled Codebase",
            defaultextension=".txt",
            initialfile=default_filename,
            filetypes=[
                ("Text files", "*.txt"),
                ("Markdown files", "*.md"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.compiled_content)
                
                file_size = len(self.compiled_content.encode('utf-8'))
                file_size_mb = file_size / (1024 * 1024)
                
                size_str = f"{file_size:,} bytes"
                if file_size_mb > 1:
                    size_str = f"{file_size_mb:.2f} MB ({file_size:,} bytes)"
                
                messagebox.showinfo(
                    "✅ Saved!",
                    f"Compiled codebase saved to:\n{file_path}\n\n"
                    f"Size: {size_str}"
                )
            except Exception as e:
                messagebox.showerror("Save Failed", f"Failed to save file:\n{str(e)}")
        
    def set_file_manager(self, file_manager: FileManager):
        """Set the file manager for this panel"""
        self.file_manager = file_manager
        
    def clear_preview(self):
        """Clear the codebase preview"""
        self.update_codebase_preview("")
        
    def export_message(self) -> Dict[str, Any]:
        """Export current message and settings"""
        return {
            "message": self.get_message(),
            "template_id": self.current_template_id,
            "file_request_mode": self.file_request_mode.get(),
            "full_prompt": self.get_full_prompt()
        }
        
    def import_message(self, data: Dict[str, Any]):
        """Import message and settings from saved data"""
        if "message" in data:
            self.set_message(data["message"])
            
        if "template_id" in data:
            template_id = data["template_id"]
            for display_text, tid in self.template_id_map.items():
                if tid == template_id:
                    self.template_var.set(display_text)
                    self.current_template_id = template_id
                    break
                    
        if "file_request_mode" in data:
            self.set_file_request_mode(data["file_request_mode"])
        elif "request_files" in data:
            # Backward compatibility
            self.file_request_mode.set("code_only" if data["request_files"] else "standard")
            
    def get_message_stats(self) -> Dict[str, int]:
        """Get statistics about the current message"""
        message = self.get_message()
        full_prompt = self.get_full_prompt()
        
        return {
            "message_chars": len(message),
            "full_prompt_chars": len(full_prompt),
            "message_words": len(message.split()) if message else 0,
            "full_prompt_words": len(full_prompt.split()) if full_prompt else 0,
            "template_used": self.current_template_id != "custom",
            "file_request_mode": self.file_request_mode.get()
        }
        
    def validate_message(self) -> tuple[bool, str]:
        """Validate the current message for submission"""
        message = self.get_message()
        
        if not message.strip():
            return False, "Please enter a message or select a template."
            
        if len(message.strip()) < 10:
            return False, "Message is too short. Please provide more detail."
            
        if self.current_template_id != "custom":
            template = self.get_current_template()
            original_prompt = template.prompt
            
            if message != original_prompt and len(message) < len(original_prompt) * 0.5:
                return False, "Message appears to be an incomplete template."
                
        return True, ""