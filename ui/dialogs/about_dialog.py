# ui/dialogs/about_dialog.py - About Dialog

"""
About dialog for Grok Codebase Reviewer
Shows version, author, and links
"""

import tkinter as tk
from tkinter import ttk
import webbrowser


def show_about_dialog(parent: tk.Tk, version: str, author: str, 
                     github_url: str, x_url: str, repo_url: str):
    """
    Show About dialog
    
    Args:
        parent: Parent window
        version: Application version
        author: Author name
        github_url: GitHub profile URL
        x_url: X (Twitter) profile URL
        repo_url: Repository URL
    """
    about = tk.Toplevel(parent)
    about.title("About Grok Codebase Reviewer")
    about.geometry("500x600")
    about.resizable(False, False)
    about.transient(parent)
    about.grab_set()
    
    # Center on parent
    parent.update_idletasks()
    x = parent.winfo_x() + (parent.winfo_width() - 500) // 2
    y = parent.winfo_y() + (parent.winfo_height() - 600) // 2
    about.geometry(f"500x600+{x}+{y}")
    
    # Main frame
    main_frame = ttk.Frame(about, padding=30)
    main_frame.pack(fill="both", expand=True)
    
    # App icon/title
    title_label = ttk.Label(
        main_frame,
        text="🤖 Grok Codebase Reviewer",
        font=("", 18, "bold")
    )
    title_label.pack(pady=(0, 10))
    
    # Version
    version_label = ttk.Label(
        main_frame,
        text=f"Version {version}",
        font=("", 10)
    )
    version_label.pack(pady=(0, 20))
    
    # Description
    desc_text = (
        "A professional tool for submitting codebases to Grok AI for analysis.\n\n"
        "Features:\n"
        "• Compile multiple files into a single prompt\n"
        "• Cost estimation before submission\n"
        "• Template-based prompts\n"
        "• Save and copy compiled codebases\n"
        "• Conversation history\n"
        "• Multiple model support\n"
        "• Duplicate submission detection"
    )
    desc_label = ttk.Label(
        main_frame,
        text=desc_text,
        justify="left",
        wraplength=440
    )
    desc_label.pack(pady=(0, 20))
    
    # Separator
    ttk.Separator(main_frame, orient="horizontal").pack(fill="x", pady=20)
    
    # Creator section
    creator_label = ttk.Label(
        main_frame,
        text="Created by",
        font=("", 9, "bold")
    )
    creator_label.pack()
    
    author_label = ttk.Label(
        main_frame,
        text=author,
        font=("", 12, "bold")
    )
    author_label.pack(pady=(5, 15))
    
    # Links frame
    links_frame = ttk.Frame(main_frame)
    links_frame.pack(pady=(0, 20))
    
    # GitHub link
    github_btn = ttk.Button(
        links_frame,
        text="🔗 GitHub Profile",
        command=lambda: webbrowser.open(github_url),
        width=20
    )
    github_btn.pack(pady=5)
    
    # X (Twitter) link
    x_btn = ttk.Button(
        links_frame,
        text="🔗 X Profile",
        command=lambda: webbrowser.open(x_url),
        width=20
    )
    x_btn.pack(pady=5)
    
    # Repository link
    repo_btn = ttk.Button(
        links_frame,
        text="🔗 Project Repository",
        command=lambda: webbrowser.open(repo_url),
        width=20
    )
    repo_btn.pack(pady=5)
    
    # Separator
    ttk.Separator(main_frame, orient="horizontal").pack(fill="x", pady=20)
    
    # Credits
    credits_text = (
        "Built with:\n"
        "• Python & Tkinter\n"
        "• ttkbootstrap (UI theme)\n"
        "• xAI Grok API\n"
        "• Requests library"
    )
    credits_label = ttk.Label(
        main_frame,
        text=credits_text,
        font=("", 9),
        justify="center"
    )
    credits_label.pack(pady=(0, 20))
    
    # Close button
    close_btn = ttk.Button(
        main_frame,
        text="Close",
        command=about.destroy,
        width=15
    )
    close_btn.pack()
    
    # Bind Escape key
    about.bind('<Escape>', lambda e: about.destroy())