#!/usr/bin/env python3
"""
Test script to debug code extraction from Grok responses
Place this file in your project root and run: python test_extraction.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.code_extractor import extract_code_from_response

# Test Case 1: Simple filename format (from your screenshot)
test_case_1 = """
Here's the corrected file:

```python
# ui/grok_panel.py

import tkinter as tk
from tkinter import ttk, messagebox

class GrokPanel(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        print("Setting up Grok panel")
```
"""

# Test Case 2: Multiple files with paths
test_case_2 = """
Here are the files:

```python
# tools/json_to_chart/cli.py
import argparse

def parse_arguments():
    parser = argparse.ArgumentParser()
    return parser.parse_args()
```

```python
# tools/json_to_chart/main.py
import sys

def main():
    print("Main function")
    
if __name__ == "__main__":
    main()
```
"""

# Test Case 3: Mix of formats
test_case_3 = """
```python
# filename: app.py
def app_main():
    pass
```

```javascript
// config.js
const config = { debug: true };
```
"""

# Test Case 4: Your actual response (paste here)
your_actual_response = """
PASTE YOUR ACTUAL GROK RESPONSE HERE

Replace this entire string with the content from your Response panel.
Include everything from where the response starts.
"""

def run_test(name, response_text):
    """Run extraction test on given response"""
    print(f"\n{'='*70}")
    print(f"TEST: {name}")
    print(f"{'='*70}")
    print(f"Input length: {len(response_text)} characters")
    print(f"\nFirst 150 chars of input:")
    print(response_text[:150])
    print(f"\n{'-'*70}")
    
    # Run extraction
    files = extract_code_from_response(response_text)
    
    # Show results
    print(f"\n{'-'*70}")
    print(f"RESULT: {len(files)} files extracted")
    print(f"{'-'*70}")
    
    if files:
        for i, file in enumerate(files, 1):
            print(f"\nFile {i}:")
            print(f"  Filename: {file.filename}")
            print(f"  Language: {file.language}")
            print(f"  Type: {file.file_type}")
            print(f"  Lines: {file.line_count}")
            print(f"  Chars: {file.char_count}")
            print(f"  Content preview (first 100 chars):")
            print(f"    {file.content[:100].replace(chr(10), ' ')}")
    else:
        print("\n⚠️  NO FILES EXTRACTED - EXTRACTION FAILED ⚠️")
        print("\nThis means:")
        print("  1. No regex patterns matched the code blocks")
        print("  2. OR matches were found but _process_match() failed")
        print("  3. Check debug output above for pattern match results")
    
    return files

def main():
    """Run all test cases"""
    print("\n" + "="*70)
    print("GROK CODE EXTRACTION DEBUGGER")
    print("="*70)
    
    # Run test cases
    test1_files = run_test("Test 1: Simple Filename Format", test_case_1)
    test2_files = run_test("Test 2: Multiple Files with Paths", test_case_2)
    test3_files = run_test("Test 3: Mixed Formats", test_case_3)
    
    # Check if user provided actual response
    if "PASTE YOUR ACTUAL" not in your_actual_response:
        test4_files = run_test("Test 4: Your Actual Response", your_actual_response)
    else:
        print(f"\n{'='*70}")
        print("TEST 4: SKIPPED - No actual response provided")
        print("="*70)
        print("\nTo test with your actual Grok response:")
        print("  1. Copy the entire response from the Response panel")
        print("  2. Replace the 'your_actual_response' variable content")
        print("  3. Run this script again")
    
    # Summary
    print(f"\n{'='*70}")
    print("SUMMARY")
    print(f"{'='*70}")
    print(f"Test 1 (Simple): {len(test1_files)} files extracted")
    print(f"Test 2 (Multiple): {len(test2_files)} files extracted")
    print(f"Test 3 (Mixed): {len(test3_files)} files extracted")
    
    total = len(test1_files) + len(test2_files) + len(test3_files)
    expected = 6  # 1 + 2 + 2 + 1
    
    if total == expected:
        print(f"\n✓ SUCCESS: All {expected} expected files extracted!")
        print("\nThe extractor is working. If 'Save Files' button is still")
        print("greyed out, the issue is in how extracted files are passed")
        print("to the UI (check response_handler.py and grok_panel.py).")
    else:
        print(f"\n✗ FAILURE: Expected {expected} files, got {total}")
        print("\nThe regex patterns or _process_match() are failing.")
        print("Check the debug output above to see which patterns matched.")
    
    print(f"\n{'='*70}\n")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
