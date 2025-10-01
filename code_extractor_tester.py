#!/usr/bin/env python3
"""
Standalone Code Extraction Tester
Tests extraction patterns on pasted Grok responses
No dependencies on main app - completely isolated
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import re
from dataclasses import dataclass
from typing import List, Dict, Optional
from pathlib import Path

@dataclass
class ExtractedFile:
    """Simple file representation"""
    filename: str
    content: str
    language: str
    line_count: int
    char_count: int
    
    def __post_init__(self):
        self.line_count = len(self.content.splitlines())
        self.char_count = len(self.content)

class ExtractionTester:
    """Tests various extraction patterns"""
    
    def __init__(self):
        self.patterns = {
            "Pattern A: # with optional description": r'```(\w+)?\s*\n#\s*([^\s\-]+\.[\w]+)[^\n]*\n(.*?)```',
            "Pattern B: filename: prefix": r'```(\w+)?\s*\n#\s*filename:\s*([^\n]+)\n(.*?)```',
            "Pattern C: // comment": r'```(\w+)?\s*\n//\s*([^\s\-]+\.[\w]+)[^\n]*\n(.*?)```',
            "Pattern D: Filename before": r'(?:File|Filename):\s*`?([^\n`]+)`?\s*\n```(\w+)?\s*\n(.*?)```',
        }
        
    def extract(self, response_text: str) -> List[ExtractedFile]:
        """Extract files from response"""
        files = []
        
        for name, pattern in self.patterns.items():
            compiled = re.compile(pattern, re.DOTALL | re.MULTILINE)
            matches = compiled.findall(response_text)
            
            for match in matches:
                try:
                    if len(match) == 3:
                        if "Filename before" in name:
                            filename, language, content = match
                        else:
                            language, filename, content = match
                    else:
                        continue
                    
                    filename = filename.strip().strip('`').strip()
                    content = content.strip()
                    
                    if filename and content:
                        # Check for duplicates
                        if not any(f.filename == filename for f in files):
                            files.append(ExtractedFile(
                                filename=filename,
                                content=content,
                                language=language or "unknown",
                                line_count=0,
                                char_count=0
                            ))
                except Exception as e:
                    print(f"Error with {name}: {e}")
                    
        return files

class ExtractionTesterGUI:
    """GUI for testing extraction"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Code Extraction Tester")
        self.root.geometry("1200x800")
        
        self.extractor = ExtractionTester()
        self.setup_ui()
        
    def setup_ui(self):
        """Create the UI"""
        # Main container
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill="both", expand=True)
        
        # Title
        title = ttk.Label(main_frame, text="Code Extraction Pattern Tester", 
                         font=("Arial", 14, "bold"))
        title.pack(pady=(0, 10))
        
        # Instructions
        instructions = ttk.Label(main_frame, 
                                text="Paste a Grok response below and click 'Test Extraction'",
                                font=("Arial", 9))
        instructions.pack(pady=(0, 10))
        
        # Create paned window (splitter)
        paned = ttk.PanedWindow(main_frame, orient="horizontal")
        paned.pack(fill="both", expand=True)
        
        # Left panel - Input
        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=1)
        
        ttk.Label(left_frame, text="Grok Response:", font=("Arial", 10, "bold")).pack(anchor="w")
        
        self.input_text = scrolledtext.ScrolledText(
            left_frame,
            wrap=tk.WORD,
            width=50,
            height=30,
            font=("Consolas", 9)
        )
        self.input_text.pack(fill="both", expand=True, pady=(5, 0))
        
        # Right panel - Results
        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=1)
        
        ttk.Label(right_frame, text="Extracted Files:", font=("Arial", 10, "bold")).pack(anchor="w")
        
        self.results_text = scrolledtext.ScrolledText(
            right_frame,
            wrap=tk.WORD,
            width=50,
            height=30,
            font=("Consolas", 9),
            state="disabled"
        )
        self.results_text.pack(fill="both", expand=True, pady=(5, 0))
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=(10, 0))
        
        # Test button
        self.test_btn = ttk.Button(
            button_frame,
            text="🔍 Test Extraction",
            command=self.test_extraction
        )
        self.test_btn.pack(side="left", padx=(0, 5))
        
        # Clear button
        self.clear_btn = ttk.Button(
            button_frame,
            text="🗑️ Clear",
            command=self.clear_all
        )
        self.clear_btn.pack(side="left", padx=(0, 5))
        
        # Load example button
        self.example_btn = ttk.Button(
            button_frame,
            text="📋 Load Example",
            command=self.load_example
        )
        self.example_btn.pack(side="left")
        
        # Status label
        self.status_label = ttk.Label(button_frame, text="Ready", foreground="gray")
        self.status_label.pack(side="right")
        
    def test_extraction(self):
        """Run extraction test"""
        response = self.input_text.get("1.0", tk.END)
        
        if not response.strip():
            messagebox.showwarning("No Input", "Please paste a Grok response first.")
            return
        
        self.status_label.config(text="Testing...", foreground="blue")
        self.root.update()
        
        try:
            files = self.extractor.extract(response)
            self.display_results(files, response)
            self.status_label.config(text=f"Found {len(files)} files", foreground="green")
        except Exception as e:
            messagebox.showerror("Error", f"Extraction failed:\n{str(e)}")
            self.status_label.config(text="Error", foreground="red")
    
    def display_results(self, files: List[ExtractedFile], original: str):
        """Display extraction results"""
        self.results_text.config(state="normal")
        self.results_text.delete("1.0", tk.END)
        
        if not files:
            self.results_text.insert("1.0", "⚠️ NO FILES EXTRACTED\n\n")
            self.results_text.insert(tk.END, "This means the regex patterns didn't match the code blocks.\n\n")
            self.results_text.insert(tk.END, "Common issues:\n")
            self.results_text.insert(tk.END, "• Code blocks don't have # filename comments\n")
            self.results_text.insert(tk.END, "• Unexpected formatting\n")
            self.results_text.insert(tk.END, "• Missing file extensions\n")
        else:
            self.results_text.insert("1.0", f"✓ EXTRACTED {len(files)} FILES\n")
            self.results_text.insert(tk.END, "=" * 70 + "\n\n")
            
            for i, file in enumerate(files, 1):
                self.results_text.insert(tk.END, f"File {i}: {file.filename}\n", "filename")
                self.results_text.insert(tk.END, f"Language: {file.language}\n")
                self.results_text.insert(tk.END, f"Lines: {file.line_count}\n")
                self.results_text.insert(tk.END, f"Characters: {file.char_count}\n")
                self.results_text.insert(tk.END, "\nContent Preview:\n", "header")
                
                preview = file.content[:300]
                if len(file.content) > 300:
                    preview += "\n... (truncated)"
                
                self.results_text.insert(tk.END, preview + "\n")
                self.results_text.insert(tk.END, "\n" + "-" * 70 + "\n\n")
        
        # Configure tags
        self.results_text.tag_config("filename", foreground="blue", font=("Consolas", 10, "bold"))
        self.results_text.tag_config("header", foreground="green", font=("Consolas", 9, "bold"))
        
        self.results_text.config(state="disabled")
    
    def clear_all(self):
        """Clear all text"""
        self.input_text.delete("1.0", tk.END)
        self.results_text.config(state="normal")
        self.results_text.delete("1.0", tk.END)
        self.results_text.config(state="disabled")
        self.status_label.config(text="Ready", foreground="gray")
    
    def load_example(self):
        """Load example response"""
        example = """Here are the corrected files:

```python
# ui/grok_panel.py
import tkinter as tk
from tkinter import ttk, messagebox

class GrokPanel(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        label = ttk.Label(self, text="Grok Panel")
        label.pack()
```

```python
# core/extractor.py
import re
from typing import List

def extract_files(text: str) -> List[str]:
    pattern = r'```.*?```'
    return re.findall(pattern, text, re.DOTALL)
```
"""
        self.input_text.delete("1.0", tk.END)
        self.input_text.insert("1.0", example)
        self.status_label.config(text="Example loaded - click Test Extraction", foreground="blue")
    
    def run(self):
        """Start the GUI"""
        self.root.mainloop()

if __name__ == "__main__":
    app = ExtractionTesterGUI()
    app.run()