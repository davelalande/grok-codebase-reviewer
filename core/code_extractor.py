# core/code_extractor.py - Parse Responses, Extract Formatted Files (WITH DEBUG LOGGING)

import re
import os
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass
import difflib
from datetime import datetime


@dataclass
class ExtractedFile:
    """Represents an extracted code file from Grok response"""
    filename: str
    content: str
    language: str
    file_type: str  # "modified", "new", "deleted"
    line_count: int
    char_count: int
    original_content: Optional[str] = None  # For diff generation
    
    def __post_init__(self):
        self.line_count = len(self.content.splitlines())
        self.char_count = len(self.content)
        
        # Detect language from filename if not provided
        if not self.language:
            self.language = self._detect_language()
            
    def _detect_language(self) -> str:
        """Detect programming language from file extension"""
        extension_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.java': 'java',
            '.cpp': 'cpp',
            '.c': 'c',
            '.h': 'c',
            '.cs': 'csharp',
            '.go': 'go',
            '.rs': 'rust',
            '.php': 'php',
            '.rb': 'ruby',
            '.swift': 'swift',
            '.kt': 'kotlin',
            '.scala': 'scala',
            '.html': 'html',
            '.css': 'css',
            '.scss': 'scss',
            '.less': 'less',
            '.json': 'json',
            '.xml': 'xml',
            '.yaml': 'yaml',
            '.yml': 'yaml',
            '.toml': 'toml',
            '.ini': 'ini',
            '.conf': 'config',
            '.md': 'markdown',
            '.txt': 'text',
            '.sh': 'bash',
            '.bat': 'batch',
            '.ps1': 'powershell',
            '.sql': 'sql',
            '.r': 'r',
            '.m': 'matlab',
            '.jl': 'julia'
        }
        
        suffix = Path(self.filename).suffix.lower()
        return extension_map.get(suffix, 'text')
        
    def generate_diff(self) -> str:
        """Generate diff against original content if available"""
        if not self.original_content:
            return f"New file: {self.filename}"
            
        original_lines = self.original_content.splitlines(keepends=True)
        new_lines = self.content.splitlines(keepends=True)
        
        diff = difflib.unified_diff(
            original_lines,
            new_lines,
            fromfile=f"a/{self.filename}",
            tofile=f"b/{self.filename}",
            n=3
        )
        
        return ''.join(diff)
        
    def get_stats(self) -> Dict[str, Any]:
        """Get file statistics"""
        return {
            "filename": self.filename,
            "language": self.language,
            "file_type": self.file_type,
            "lines": self.line_count,
            "characters": self.char_count,
            "size_kb": round(self.char_count / 1024, 2)
        }


class CodeExtractor:
    """
    Extracts and processes code files from Grok API responses.
    Handles multiple code block formats and provides file management utilities.
    """
    
    def __init__(self, debug: bool = True):
        self.debug = debug  # Enable debug logging by default
        
        # Regex patterns for different code block formats
        # Pattern priority: Most specific to least specific
        self.code_block_patterns = [
            # Pattern 0: BEST - Handles paths with # comment (e.g., # tools/json_to_chart/cli.py)
            # Captures: (language, filename_with_path, content)
            r'```(\w+)?\s*\n#\s*([^\s\-]+(?:/|\\)[^\s\-]*\.[\w]+)[^\n]*\n(.*?)```',
            
            # Pattern 1: Standard markdown with "filename:" prefix
            r'```(\w+)?\s*\n#\s*filename:\s*([^\n]+)\n(.*?)```',
            
            # Pattern 2: JavaScript-style // comment
            r'```(\w+)?\s*\n//\s*([^\s\-]+\.[\w]+)[^\n]*\n(.*?)```',
            
            # Pattern 3: Filename before code block
            r'(?:File|Filename):\s*`?([^\n`]+)`?\s*\n```(\w+)?\s*\n(.*?)```',
            
            # Pattern 4: HTML/XML style comment
            r'```(\w+)?\s*\n<!--\s*([^\n]+)\s*-->\n(.*?)```',
            
            # Pattern 5: Simple filename prefix (fallback)
            r'```(\w+)?\s*\n(?:#|//|--)\s*([^\n]+)\n(.*?)```',
            
            # NEW Pattern 6: NO BACKTICKS - Fallback for when Grok doesn't wrap in markdown
            # Matches: # filename.py followed by code until next # filename, todo list, or end
            # This is LESS reliable but catches raw code dumps
            r'(?:^|\n)#\s*([^\s\-]+(?:/|\\)?[^\s\-]*\.[\w]+)\s*\n((?:(?!(?:^|\n)(?:#\s*[^\s\-]+\.[\w]+|\*\*Implementation|Implementation Checklist|\-\s*\[)).)+)',
        ]
        
        # Compile patterns for efficiency
        self.compiled_patterns = [re.compile(pattern, re.DOTALL | re.MULTILINE) 
                                for pattern in self.code_block_patterns]
        
        self._log(f"CodeExtractor initialized with {len(self.code_block_patterns)} patterns")

    def _log(self, message: str):
        """Debug logging helper"""
        if self.debug:
            timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            print(f"[{timestamp}] CodeExtractor: {message}")

    def extract_files(self, response_text: str, 
                    original_files: Dict[str, str] = None) -> List[ExtractedFile]:
        """
        Extract all code files from a Grok response
        """
        self._log(f"\n{'='*70}")
        self._log(f"EXTRACTION DEBUG START")
        self._log(f"{'='*70}")
        self._log(f"Response length: {len(response_text)} characters")
        self._log(f"First 300 chars:\n{response_text[:300]}")
        self._log(f"{'-'*70}")
        
        extracted_files = []
        original_files = original_files or {}
        
        # Try each pattern in order of specificity
        for pattern_idx, pattern in enumerate(self.compiled_patterns):
            self._log(f"\nTrying Pattern {pattern_idx}:")
            self._log(f"  Regex: {self.code_block_patterns[pattern_idx][:100]}...")
            
            matches = pattern.findall(response_text)
            self._log(f"  Found {len(matches)} raw matches")
            
            if matches:
                # Show first match structure
                first_match = matches[0]
                self._log(f"  First match structure: {len(first_match)} groups")
                for i, group in enumerate(first_match):
                    preview = str(group)[:100] if group else "(empty)"
                    self._log(f"    Group {i}: {preview}")
            
            for match_idx, match in enumerate(matches):
                self._log(f"\n  Processing match {match_idx + 1}/{len(matches)}:")
                
                extracted_file = self._process_match(match, pattern_idx, original_files)
                
                if extracted_file:
                    self._log(f"    ✅ SUCCESS: {extracted_file.filename}")
                    self._log(f"       Language: {extracted_file.language}")
                    self._log(f"       Lines: {extracted_file.line_count}")
                    self._log(f"       Content preview: {extracted_file.content[:80]}...")
                    
                    # Check for duplicates
                    existing = next((f for f in extracted_files if f.filename == extracted_file.filename), None)
                    if not existing:
                        extracted_files.append(extracted_file)
                        self._log(f"       Added to results (total: {len(extracted_files)})")
                    elif len(extracted_file.content) > len(existing.content):
                        self._log(f"       Replacing shorter version")
                        extracted_files.remove(existing)
                        extracted_files.append(extracted_file)
                    else:
                        self._log(f"       Skipped (duplicate with same/less content)")
                else:
                    self._log(f"    ❌ FAILED: Could not create ExtractedFile")
        
        self._log(f"\n{'='*70}")
        self._log(f"EXTRACTION COMPLETE")
        self._log(f"Total files extracted: {len(extracted_files)}")
        for i, f in enumerate(extracted_files, 1):
            self._log(f"  {i}. {f.filename} ({f.line_count} lines, {f.language})")
        self._log(f"{'='*70}\n")
        
        return extracted_files
        
    def _process_match(self, match: Tuple, pattern_index: int, 
                      original_files: Dict[str, str]) -> Optional[ExtractedFile]:
        """Process a regex match into an ExtractedFile"""
        
        try:
            self._log(f"      _process_match: pattern_index={pattern_index}, groups={len(match)}")
            
            # Pattern 0: r'```(\w+)?\s*\n#\s*([^\s\-]+(?:/|\\)[^\s\-]*\.[\w]+)[^\n]*\n(.*?)```'
            # Returns: (language, filename_with_path, content)
            if pattern_index == 0:
                if len(match) != 3:
                    self._log(f"      ERROR: Pattern 0 expected 3 groups, got {len(match)}")
                    return None
                language, filename, content = match
                self._log(f"      Pattern 0: lang='{language}', file='{filename}', content_len={len(content)}")
                
            # Pattern 1: r'```(\w+)?\s*\n#\s*filename:\s*([^\n]+)\n(.*?)```'
            # Returns: (language, filename, content)
            elif pattern_index == 1:
                if len(match) != 3:
                    self._log(f"      ERROR: Pattern 1 expected 3 groups, got {len(match)}")
                    return None
                language, filename, content = match
                self._log(f"      Pattern 1: lang='{language}', file='{filename}', content_len={len(content)}")
                
            # Pattern 2: r'```(\w+)?\s*\n//\s*([^\s\-]+\.[\w]+)[^\n]*\n(.*?)```'
            # Returns: (language, filename, content)
            elif pattern_index == 2:
                if len(match) != 3:
                    self._log(f"      ERROR: Pattern 2 expected 3 groups, got {len(match)}")
                    return None
                language, filename, content = match
                self._log(f"      Pattern 2: lang='{language}', file='{filename}', content_len={len(content)}")
                
            # Pattern 3: r'(?:File|Filename):\s*`?([^\n`]+)`?\s*\n```(\w+)?\s*\n(.*?)```'
            # Returns: (filename, language, content) - NOTE: filename first!
            elif pattern_index == 3:
                if len(match) != 3:
                    self._log(f"      ERROR: Pattern 3 expected 3 groups, got {len(match)}")
                    return None
                filename, language, content = match
                self._log(f"      Pattern 3: file='{filename}', lang='{language}', content_len={len(content)}")
                
            # Pattern 4: r'```(\w+)?\s*\n<!--\s*([^\n]+)\s*-->\n(.*?)```'
            # Returns: (language, filename, content)
            elif pattern_index == 4:
                if len(match) != 3:
                    self._log(f"      ERROR: Pattern 4 expected 3 groups, got {len(match)}")
                    return None
                language, filename, content = match
                self._log(f"      Pattern 4: lang='{language}', file='{filename}', content_len={len(content)}")
                
            # Pattern 5: r'```(\w+)?\s*\n(?:#|//|--)\s*([^\n]+)\n(.*?)```'
            # Returns: (language, filename, content)
            elif pattern_index == 5:
                if len(match) != 3:
                    self._log(f"      ERROR: Pattern 5 expected 3 groups, got {len(match)}")
                    return None
                language, filename, content = match
                self._log(f"      Pattern 5: lang='{language}', file='{filename}', content_len={len(content)}")
                
            # NEW Pattern 6: r'(?:^|\n)#\s*([^\s\-]+(?:/|\\)?[^\s\-]*\.[\w]+)\s*\n((?:(?!(?:^|\n)(?:#\s*[^\s\-]+\.[\w]+|\*\*Implementation|Implementation Checklist|\-\s*\[)).)+)'
            # Returns: (filename, content) - NO language, only 2 groups!
            elif pattern_index == 6:
                if len(match) != 2:
                    self._log(f"      ERROR: Pattern 6 expected 2 groups, got {len(match)}")
                    return None
                filename, content = match
                
                # Detect language from filename extension
                file_ext = Path(filename).suffix.lower()
                language_map = {
                    '.py': 'python', '.js': 'javascript', '.ts': 'typescript',
                    '.java': 'java', '.cpp': 'cpp', '.c': 'c', '.cs': 'csharp',
                    '.go': 'go', '.rs': 'rust', '.php': 'php', '.rb': 'ruby'
                }
                language = language_map.get(file_ext, 'text')
                
                self._log(f"      Pattern 6 (NO BACKTICKS): file='{filename}', lang='{language}', content_len={len(content)}")
                
            else:
                self._log(f"      ERROR: Unknown pattern index {pattern_index}")
                return None
                
            # Clean up filename
            filename = filename.strip().strip('`').strip()
            self._log(f"      Cleaned filename: '{filename}'")
            
            # Validate filename
            if not filename:
                self._log(f"      REJECT: Empty filename after cleaning")
                return None
            
            # Must have file extension
            if '.' not in filename:
                self._log(f"      REJECT: No file extension in '{filename}'")
                return None
                
            # Clean up content - APPLY TO ALL PATTERNS
            content = content.strip()
            content = self._clean_extracted_content(content)
            self._log(f"      After cleaning: content_len={len(content)}")
            
            if not content:
                self._log(f"      REJECT: Empty content")
                return None
                
            # Determine file type
            file_type = "new"
            original_content = None
            
            if filename in original_files:
                file_type = "modified"
                original_content = original_files[filename]
                self._log(f"      File type: MODIFIED (found in originals)")
            else:
                self._log(f"      File type: NEW")
                
            # Create ExtractedFile
            extracted = ExtractedFile(
                filename=filename,
                content=content,
                language=language or "",
                file_type=file_type,
                line_count=0,  # Will be calculated in __post_init__
                char_count=0,  # Will be calculated in __post_init__
                original_content=original_content
            )
            
            self._log(f"      Created ExtractedFile successfully")
            return extracted
            
        except ValueError as e:
            self._log(f"      ERROR (ValueError): {e}")
            return None
        except Exception as e:
            self._log(f"      ERROR (Exception): {type(e).__name__}: {e}")
            import traceback
            self._log(f"      Traceback: {traceback.format_exc()}")
            return None
    
    def _clean_extracted_content(self, content: str) -> str:
        """
        Clean extracted content to remove todo lists and other non-code text
        
        Args:
            content: Raw extracted content
            
        Returns:
            Cleaned content with only code
        """
        lines = content.split('\n')
        cleaned_lines = []
        
        for line in lines:
            stripped = line.strip()
            
            # Stop at todo list markers
            if any(marker in stripped for marker in [
                '**Implementation Checklist',
                'Implementation Checklist:',
                '**TODO:', 
                '**Next Steps:',
                '- [ ]',  # Checkbox items
                '- [x]',  # Completed checkbox items
            ]):
                self._log(f"      Stopping at todo marker: {stripped[:50]}")
                break
                
            # Stop at obvious non-code sections
            if any(marker in stripped.lower() for marker in [
                'cost:', 
                'tokens:',
                'note:',
                'explanation:',
                'here are the',
                'here is the',
                'the above code',
                'this implementation'
            ]):
                self._log(f"      Stopping at explanation marker: {stripped[:50]}")
                break
            
            cleaned_lines.append(line)
        
        cleaned_content = '\n'.join(cleaned_lines).strip()
        
        # Remove trailing markdown artifacts
        cleaned_content = self._remove_trailing_markdown(cleaned_content)
        
        return cleaned_content
    
    def _remove_trailing_markdown(self, content: str) -> str:
        """
        Remove trailing backticks and code block markers that may have been captured
        
        Args:
            content: Content that may have trailing markdown
            
        Returns:
            Content with trailing markdown removed
        """
        # Remove trailing ``` or ~~~ followed by optional language identifier
        patterns_to_remove = [
            r'```+\s*$',           # Trailing backticks at end
            r'~~~+\s*$',           # Trailing tildes at end  
            r'```+\s*\n```+\w*\s*$',  # ``` followed by ```python
            r'~~~+\s*\n~~~+\w*\s*$',  # ~~~ followed by ~~~python
            r'```+\w*\s*\n```+\w*\s*$',  # ```python\n```python
        ]
        
        for pattern in patterns_to_remove:
            content = re.sub(pattern, '', content, flags=re.MULTILINE)
        
        # Also remove any lines that are just markdown code fences
        lines = content.split('\n')
        cleaned_lines = []
        
        for line in lines:
            stripped = line.strip()
            # Skip lines that are just backticks or tildes with optional language
            if re.match(r'^[`~]{3,}[\w]*$', stripped):
                self._log(f"      Removed trailing fence: {stripped}")
                continue
            cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines).strip()
            
    def extract_inline_code(self, response_text: str) -> List[str]:
        """Extract inline code snippets (single backticks)"""
        inline_pattern = r'`([^`\n]+)`'
        matches = re.findall(inline_pattern, response_text)
        
        # Filter out very short matches (likely not code)
        return [match for match in matches if len(match) > 5]
        
    def detect_file_operations(self, response_text: str) -> Dict[str, List[str]]:
        """
        Detect mentioned file operations in the response
        
        Returns:
            Dict with 'create', 'modify', 'delete', 'rename' keys
        """
        
        operations = {
            'create': [],
            'modify': [],
            'delete': [],
            'rename': []
        }
        
        # Patterns for different operations
        create_patterns = [
            r'create\s+(?:a\s+new\s+)?file\s+(?:called\s+)?[`"]?([^`"\s]+)[`"]?',
            r'new\s+file\s*:\s*[`"]?([^`"\s]+)[`"]?',
            r'add\s+(?:a\s+)?file\s+[`"]?([^`"\s]+)[`"]?'
        ]
        
        modify_patterns = [
            r'(?:modify|update|change|edit)\s+[`"]?([^`"\s]+\.[\w]+)[`"]?',
            r'in\s+[`"]?([^`"\s]+\.[\w]+)[`"]?,?\s+(?:change|update|modify)',
            r'update\s+the\s+[`"]?([^`"\s]+\.[\w]+)[`"]?\s+file'
        ]
        
        delete_patterns = [
            r'(?:delete|remove)\s+[`"]?([^`"\s]+\.[\w]+)[`"]?',
            r'[`"]?([^`"\s]+\.[\w]+)[`"]?\s+(?:should be|can be)\s+(?:deleted|removed)'
        ]
        
        rename_patterns = [
            r'rename\s+[`"]?([^`"\s]+\.[\w]+)[`"]?\s+to\s+[`"]?([^`"\s]+\.[\w]+)[`"]?',
            r'move\s+[`"]?([^`"\s]+\.[\w]+)[`"]?\s+to\s+[`"]?([^`"\s]+\.[\w]+)[`"]?'
        ]
        
        # Search for operations
        text_lower = response_text.lower()
        
        for pattern in create_patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            operations['create'].extend(matches)
            
        for pattern in modify_patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            operations['modify'].extend(matches)
            
        for pattern in delete_patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            operations['delete'].extend(matches)
            
        for pattern in rename_patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            if matches:
                for match in matches:
                    if isinstance(match, tuple):
                        operations['rename'].append(f"{match[0]} -> {match[1]}")
                        
        # Remove duplicates and clean up
        for key in operations:
            operations[key] = list(set(operations[key]))
            
        return operations
        
    def validate_extracted_files(self, files: List[ExtractedFile]) -> List[Dict[str, Any]]:
        """
        Validate extracted files for common issues
        
        Returns:
            List of validation issues found
        """
        
        issues = []
        
        for file in files:
            file_issues = []
            
            # Check for very short files
            if file.line_count < 3:
                file_issues.append("File is very short (< 3 lines)")
                
            # Check for incomplete code blocks
            if file.content.count('{') != file.content.count('}'):
                file_issues.append("Mismatched braces - file may be incomplete")
                
            if file.content.count('(') != file.content.count(')'):
                file_issues.append("Mismatched parentheses - file may be incomplete")
                
            # Check for common syntax errors in Python
            if file.language == 'python':
                lines = file.content.splitlines()
                for i, line in enumerate(lines, 1):
                    stripped = line.strip()
                    if stripped.endswith(':') and i < len(lines):
                        next_line = lines[i].strip() if i < len(lines) else ""
                        if next_line and not next_line.startswith((' ', '\t')):
                            file_issues.append(f"Line {i}: Missing indentation after ':' ")
                            
            # Check filename validity
            invalid_chars = ['<', '>', ':', '"', '|', '?', '*']
            if any(char in file.filename for char in invalid_chars):
                file_issues.append("Filename contains invalid characters")
                
            if file_issues:
                issues.append({
                    "filename": file.filename,
                    "issues": file_issues
                })
                
        return issues
        
    def generate_summary(self, files: List[ExtractedFile]) -> Dict[str, Any]:
        """Generate summary of extracted files"""
        
        if not files:
            return {"total_files": 0}
            
        total_lines = sum(f.line_count for f in files)
        total_chars = sum(f.char_count for f in files)
        
        languages = {}
        file_types = {}
        
        for file in files:
            languages[file.language] = languages.get(file.language, 0) + 1
            file_types[file.file_type] = file_types.get(file.file_type, 0) + 1
            
        largest_file = max(files, key=lambda f: f.char_count)
        
        return {
            "total_files": len(files),
            "total_lines": total_lines,
            "total_characters": total_chars,
            "average_lines_per_file": round(total_lines / len(files), 1),
            "languages": languages,
            "file_types": file_types,
            "largest_file": {
                "filename": largest_file.filename,
                "lines": largest_file.line_count,
                "chars": largest_file.char_count
            }
        }
        
    def save_files(self, files: List[ExtractedFile], base_directory: Path, 
                  create_subdirs: bool = True, backup_existing: bool = True) -> Dict[str, Any]:
        """
        Save extracted files to disk
        
        Args:
            files: List of files to save
            base_directory: Directory to save files in
            create_subdirs: Whether to create subdirectories for nested paths
            backup_existing: Whether to backup existing files
            
        Returns:
            Dict with save results
        """
        
        results = {
            "saved": [],
            "errors": [],
            "backups": []
        }
        
        base_directory = Path(base_directory)
        base_directory.mkdir(parents=True, exist_ok=True)
        
        for file in files:
            try:
                file_path = base_directory / file.filename
                
                # Create subdirectories if needed
                if create_subdirs:
                    file_path.parent.mkdir(parents=True, exist_ok=True)
                    
                # Backup existing file if requested
                if backup_existing and file_path.exists():
                    backup_path = file_path.with_suffix(f"{file_path.suffix}.backup")
                    file_path.rename(backup_path)
                    results["backups"].append(str(backup_path))
                    
                # Save the file
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(file.content)
                    
                results["saved"].append(str(file_path))
                
            except Exception as e:
                results["errors"].append(f"{file.filename}: {str(e)}")
                
        return results


# Convenience functions

def extract_code_from_response(response_text: str, 
                             original_files: Dict[str, str] = None) -> List[ExtractedFile]:
    """
    Convenience function to extract code files from a response
    
    Args:
        response_text: Grok API response text
        original_files: Optional dict of original file contents for diff generation
        
    Returns:
        List of extracted files
    """
    extractor = CodeExtractor(debug=True)  # Enable debug by default
    return extractor.extract_files(response_text, original_files)


def save_extracted_files(files: List[ExtractedFile], directory: str) -> Dict[str, Any]:
    """
    Convenience function to save extracted files
    
    Args:
        files: List of ExtractedFile objects
        directory: Directory path to save files
        
    Returns:
        Save results dict
    """
    extractor = CodeExtractor(debug=False)  # No debug for save operations
    return extractor.save_files(files, Path(directory))