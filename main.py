#!/usr/bin/env python3
"""
Grok Codebase Reviewer v1.0
A clean, efficient tool for submitting codebases to Grok for analysis

Created by Dave Lalande
https://github.com/davelalande
https://x.com/davelalande

Entry Point - Minimal orchestration, delegates to AppController
"""

import sys
import traceback
from tkinter import messagebox

# Check Python version
if sys.version_info < (3, 7):
    print("Error: Python 3.7 or higher required")
    sys.exit(1)

# Import after version check
try:
    from app.app_controller import AppController
except ImportError as e:
    print(f"Error importing application modules: {e}")
    traceback.print_exc()
    sys.exit(1)


def main():
    """Application entry point"""
    print("=== Grok Codebase Reviewer v1.0 Starting ===")
    
    try:
        # Create and run application
        app = AppController()
        app.run()
        
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
        sys.exit(0)
        
    except Exception as e:
        print(f"✗ Fatal error: {e}")
        traceback.print_exc()
        messagebox.showerror("Fatal Error", f"Application failed to start:\n{str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()