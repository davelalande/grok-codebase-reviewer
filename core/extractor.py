# core/code_extractor.py - Parse Responses, Extract Formatted Files

import re
import os
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass
import difflib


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
    
    def __init__(self):
        # Regex patterns for different code block formats
        self.code_block_patterns = [
            # Standard markdown with filename comment
            r'```(\w+)?\s*\n#\s*filename:\s*([^\n]+)\n(.*?)```',
            
            # Standard markdown with filename in first line
            r'```(\w+)?\s*\n//\s*([^\n]+\.[\w]+)\n(.*?)```',
            
            # Filename before code block
            r'(?:File|Filename):\s*`?([^\n`]+)`?\s*\n```(\w+)?\s*\n(.*?)```',
            
            # HTML/XML style comment with filename
            r'```(\w+)?\s*\n<!--\s*([^\n]+)\s*-->\n(.*?)```',
            
            # Simple filename prefix
            r'```(\w+)?\s*\n(?:#|//|--)\s*([^\n]+)\n(.*?)```',
            
            # Just language and code (no filename)
            r'```(\w+)\s*\n(.*?)```'
        ]
        
        # Compile patterns for efficiency
        self.compiled_patterns = [re.compile(pattern, re.DOTALL | re.MULTILINE) 
                                 for pattern in self.code_block_patterns]
        
    def extract_files(self, response_text: str, 
                     original_files: Dict[str, str] = None) -> List[ExtractedFile]:
        """
        Extract all code files from a Grok response
        
        Args:
            response_text: The full response text from Grok
            original_files: Dict mapping filenames to original content for diff generation
            
        Returns:
            List of ExtractedFile objects
        """
        
        extracted_files = []
        original_files = original_files or {}
        
        # Try each pattern in order of specificity
        for i, pattern in enumerate(self.compiled_patterns):
            matches = pattern.findall(response_text)
            
            for match in matches:
                extracted_file = self._process_match(match, i, original_files)
                if extracted_file:
                    # Check for duplicates (same filename)
                    existing = next((f for f in extracted_files if f.filename == extracted_file.filename), None)
                    if not existing:
                        extracted_files.append(extracted_file)
                    elif len(extracted_file.content) > len(existing.content):
                        # Replace with longer/more complete version
                        extracted_files.remove(existing)
                        extracted_files.append(extracted_file)
                        
        return extracted_files
        
    def _process_match(self, match: Tuple, pattern_index: int, 
                      original_files: Dict[str, str]) -> Optional[ExtractedFile]:
        """Process a regex match into an ExtractedFile"""
        
        try:
            if pattern_index < 5:  # Patterns with filename
                if pattern_index == 0:  # filename comment
                    language, filename, content = match
                elif pattern_index == 1:  # filename in first line  
                    language, filename, content = match
                elif pattern_index == 2:  # filename before block
                    filename, language, content = match
                elif pattern_index == 3:  # HTML comment
                    language, filename, content = match
                elif pattern_index == 4:  # simple prefix
                    language, filename, content = match
                    
                # Clean up filename
                filename = filename.strip().strip('`').strip()
                if not filename:
                    return None
                    
            else:  # Pattern without filename (index 5)
                language, content = match
                filename = f"extracted_code.{language}" if language else "extracted_code.txt"
                
            # Clean up content
            content = content.strip()
            if not content:
                return None
                
            # Determine file type
            file_type = "new"
            original_content = None
            
            if filename in original_files:
                file_type = "modified"
                original_content = original_files[filename]
            else:
                # Check if it's a common filename that might exist
                common_files = ["main.py", "app.py", "index.js", "style.css", "README.md"]
                if filename in common_files:
                    file_type = "modified"  # Assume modification of common file
                    
            return ExtractedFile(
                filename=filename,
                content=content,
                language=language or "",
                file_type=file_type,
                line_count=0,  # Will be calculated in __post_init__
                char_count=0,  # Will be calculated in __post_init__
                original_content=original_content
            )
            
        except Exception as e:
            print(f"Warning: Error processing code match: {e}")
            return None
            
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
    extractor = CodeExtractor()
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
    extractor = CodeExtractor()
    return extractor.save_files(files, Path(directory))