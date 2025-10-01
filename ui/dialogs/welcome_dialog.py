# ui/dialogs/welcome_dialog.py - Welcome Dialog (UPDATED INSTRUCTIONS)

"""
Welcome dialog for Grok Codebase Reviewer
Shows version, author, and links
UPDATED: Better instructions for radio buttons and three-panel layout
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional

try:
    import ttkbootstrap as ttk_bs
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    BOOTSTRAP_AVAILABLE = False

from config.settings import Settings


def show_welcome_dialog(parent: tk.Tk, settings: Optional[Settings] = None, force_show: bool = False):
    """
    Show welcome dialog with usage instructions
    
    Args:
        parent: Parent window
        settings: Settings instance (to save "don't show again" preference)
        force_show: If True, show even if user has disabled it
    """
    # Check if we should show
    if not force_show and settings and not settings.should_show_welcome():
        return
    
    welcome = tk.Toplevel(parent)
    welcome.title("Welcome to Grok Codebase Reviewer")
    welcome.geometry("700x600")
    welcome.resizable(False, False)
    welcome.transient(parent)
    welcome.grab_set()
    
    # Center on parent
    parent.update_idletasks()
    x = parent.winfo_x() + (parent.winfo_width() - 700) // 2
    y = parent.winfo_y() + (parent.winfo_height() - 600) // 2
    welcome.geometry(f"700x600+{x}+{y}")
    
    # Main frame
    if BOOTSTRAP_AVAILABLE:
        main_frame = ttk_bs.Frame(welcome, padding=20)
    else:
        main_frame = ttk.Frame(welcome, padding=20)
    main_frame.pack(fill="both", expand=True)
    
    # Title
    title_label = ttk.Label(
        main_frame,
        text="🚀 Welcome to Grok Codebase Reviewer!",
        font=("", 16, "bold")
    )
    title_label.pack(pady=(0, 15))
    
    # Subtitle
    subtitle_label = ttk.Label(
        main_frame,
        text="Three panels, three steps, powerful results:",
        font=("", 11)
    )
    subtitle_label.pack(pady=(0, 15))
    
    # Steps frame
    steps_frame = ttk.Frame(main_frame)
    steps_frame.pack(fill="both", expand=True, pady=(0, 15))
    
    # Step 1: File Panel (Left)
    step1_frame = create_step_frame(
        steps_frame,
        step_num="1",
        title="Select Files (📁 File Panel - Left Side)",
        description="Add individual files or entire folders. The app automatically filters by extension (.py, .js, .md, etc.) and excludes junk directories like __pycache__ and node_modules. Watch the file count and character count in the status bar at the bottom.",
        icon="📁"
    )
    step1_frame.pack(fill="x", pady=(0, 10))
    
    # Step 2: Preview Panel (Middle)
    step2_frame = create_step_frame(
        steps_frame,
        step_num="2",
        title="Compile & Configure (💬 Preview Panel - Center)",
        description="Click 'Compile Codebase' to merge files into one document. Choose a template or write custom instructions. IMPORTANT: Use the radio buttons to control what Grok returns:\n" +
                   "• Standard Response = Analysis only\n" +
                   "• Code Files Only = Get corrected code\n" +
                   "• Code Files + Todo = Get code + step-by-step checklist",
        icon="💬"
    )
    step2_frame.pack(fill="x", pady=(0, 10))
    
    # Step 3: Grok Panel (Right)
    step3_frame = create_step_frame(
        steps_frame,
        step_num="3",
        title="Submit & Save (🤖 Grok Panel - Right Side)",
        description="Enter your Grok API key, select a model (grok-code-fast-1 for coding tasks), and click 'Submit to Grok'. You'll see a cost estimate before submission. Responses appear here with 'Copy Response' and 'Save Files' buttons when code is extracted.",
        icon="🤖"
    )
    step3_frame.pack(fill="x", pady=(0, 15))
    
    # Bottom frame with checkbox and button
    bottom_frame = ttk.Frame(main_frame)
    bottom_frame.pack(fill="x", pady=(5, 0))
    
    # "Don't show this again" checkbox
    dont_show_var = tk.BooleanVar(value=False)
    dont_show_check = ttk.Checkbutton(
        bottom_frame,
        text="I got it, please don't show this again",
        variable=dont_show_var
    )
    dont_show_check.pack(side="left")
    
    # Close button
    def on_close():
        # Save preference if checked
        if dont_show_var.get() and settings:
            settings.set_show_welcome(False)
        welcome.destroy()
    
    if BOOTSTRAP_AVAILABLE:
        close_btn = ttk_bs.Button(
            bottom_frame,
            text="Got it, let's start!",
            command=on_close,
            bootstyle="success",
            width=18
        )
    else:
        close_btn = ttk.Button(
            bottom_frame,
            text="Got it, let's start!",
            command=on_close,
            width=18
        )
    close_btn.pack(side="right")
    
    # Bind Escape and Return keys
    welcome.bind('<Escape>', lambda e: on_close())
    welcome.bind('<Return>', lambda e: on_close())
    
    # Focus the close button
    close_btn.focus_set()


def create_step_frame(parent, step_num: str, title: str, description: str, icon: str):
    """
    Create a step instruction frame
    
    Args:
        parent: Parent frame
        step_num: Step number (1, 2, 3)
        title: Step title
        description: Step description
        icon: Emoji icon
        
    Returns:
        Configured frame
    """
    try:
        import ttkbootstrap as ttk_bs
        frame = ttk_bs.Frame(parent, bootstyle="info")
    except ImportError:
        frame = ttk.Frame(parent, relief="solid", borderwidth=1)
    
    frame_inner = ttk.Frame(frame, padding=10)
    frame_inner.pack(fill="both", expand=True)
    
    # Header with icon and step number
    header_frame = ttk.Frame(frame_inner)
    header_frame.pack(fill="x", pady=(0, 6))
    
    # Combined icon + step + title on one line
    combined_label = ttk.Label(
        header_frame,
        text=f"{icon} Step {step_num}: {title}",
        font=("", 11, "bold")
    )
    combined_label.pack(side="left")
    
    # Description
    desc_label = ttk.Label(
        frame_inner,
        text=description,
        wraplength=550,
        justify="left",
        font=("", 9)
    )
    desc_label.pack(fill="x")
    
    return frame