# core/file_manager.py - File Operations, Compilation, Filtering

import os
import chardet
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass


@dataclass
class FileInfo:
    """Information about a selected file"""
    path: Path
    relative_path: str
    size: int
    encoding: str
    char_count: Optional[int] = None
    
    def __post_init__(self):
        self.name = self.path.name
        self.extension = self.path.suffix.lower()


class FileManager:
    """
    Manages file selection, scanning, and codebase compilation.
    Handles encoding detection, filtering, and content compilation.
    """
    
    def __init__(self, settings=None):
        self.settings = settings
        self.selected_files: List[FileInfo] = []
        self._compiled_content = ""
        self._total_char_count = 0
        
        # Default file extensions and exclude patterns
        self.default_extensions = [".py", ".txt", ".md", ".js", ".html", ".css", ".json", ".yaml", ".yml"]
        self.default_excludes = [".git", "__pycache__", ".pyc", "node_modules", ".env", ".venv"]
        
    def get_file_extensions(self) -> List[str]:
        """Get allowed file extensions from settings or defaults"""
        if self.settings:
            return self.settings.get_file_extensions()
        return self.default_extensions
        
    def get_exclude_patterns(self) -> List[str]:
        """Get exclude patterns from settings or defaults"""
        if self.settings:
            return self.settings.get_exclude_patterns()
        return self.default_excludes
        
    def add_files(self, file_paths: List[str]) -> Tuple[int, List[str]]:
        """
        Add multiple files to selection
        Returns: (count_added, list_of_errors)
        """
        added_count = 0
        errors = []
        
        for file_path in file_paths:
            try:
                if self.add_file(file_path):
                    added_count += 1
            except Exception as e:
                errors.append(f"{file_path}: {str(e)}")
                
        return added_count, errors
        
    def add_file(self, file_path: str) -> bool:
        """
        Add a single file to selection
        Returns: True if added, False if already exists or filtered out
        """
        path = Path(file_path)
        
        # Check if file exists
        if not path.exists() or not path.is_file():
            raise ValueError(f"File does not exist: {file_path}")
            
        # Check if already selected
        if any(f.path == path for f in self.selected_files):
            return False
            
        # Check extension filter
        if not self._is_extension_allowed(path.suffix.lower()):
            raise ValueError(f"File type not allowed: {path.suffix}")
            
        # Detect encoding and get file info
        file_info = self._get_file_info(path)
        self.selected_files.append(file_info)
        
        return True
        
    def add_directory(self, directory_path: str, recursive: bool = True) -> Tuple[int, List[str]]:
        """
        Add all valid files from a directory
        Returns: (count_added, list_of_errors)
        """
        path = Path(directory_path)
        
        if not path.exists() or not path.is_dir():
            raise ValueError(f"Directory does not exist: {directory_path}")
            
        added_count = 0
        errors = []
        
        # Get all files
        if recursive:
            file_iterator = path.rglob("*")
        else:
            file_iterator = path.iterdir()
            
        for file_path in file_iterator:
            if not file_path.is_file():
                continue
                
            # Check exclude patterns
            if self._is_excluded(file_path, path):
                continue
                
            # Check extension
            if not self._is_extension_allowed(file_path.suffix.lower()):
                continue
                
            try:
                if self.add_file(str(file_path)):
                    added_count += 1
            except Exception as e:
                errors.append(f"{file_path}: {str(e)}")
                
        return added_count, errors
        
    def remove_files(self, indices: List[int]):
        """Remove files by indices"""
        # Sort indices in reverse order to avoid index shifting issues
        for index in sorted(indices, reverse=True):
            if 0 <= index < len(self.selected_files):
                del self.selected_files[index]
                
    def clear_all(self):
        """Clear all selected files"""
        self.selected_files.clear()
        self._compiled_content = ""
        self._total_char_count = 0
        
    def get_file_count(self) -> int:
        """Get number of selected files"""
        return len(self.selected_files)
        
    def get_total_char_count(self) -> int:
        """Get total character count of all files"""
        if not self._total_char_count:
            self._calculate_char_count()
        return self._total_char_count
        
    def get_file_list(self) -> List[FileInfo]:
        """Get list of selected files"""
        return self.selected_files.copy()
        
    def compile_codebase(self) -> str:
        """
        Compile all selected files into a single text document
        Returns: compiled content
        """
        if not self.selected_files:
            return ""
            
        compiled_parts = []
        total_chars = 0
        
        for file_info in self.selected_files:
            try:
                content = self._read_file_content(file_info)
                char_count = len(content)
                total_chars += char_count
                
                # Create file header
                header = f"# {file_info.relative_path}"
                separator = "=" * 80
                footer = f"# End of {file_info.relative_path} ({char_count:,} characters)"
                
                # Combine parts
                file_section = f"{header}\n\n{content}\n\n{footer}\n\n{separator}\n\n"
                compiled_parts.append(file_section)
                
            except Exception as e:
                error_section = f"# Error reading {file_info.relative_path}\n# {str(e)}\n\n{'=' * 80}\n\n"
                compiled_parts.append(error_section)
                
        self._compiled_content = "".join(compiled_parts).strip()
        self._total_char_count = total_chars
        
        return self._compiled_content
        
    def get_compiled_content(self) -> str:
        """Get the last compiled content"""
        return self._compiled_content
        
    def _get_file_info(self, path: Path) -> FileInfo:
        """Get file information including encoding detection"""
        # Get basic info
        stat = path.stat()
        size = stat.st_size
        
        # Calculate relative path
        try:
            relative_path = str(path.relative_to(Path.cwd())).replace("\\", "/")
        except ValueError:
            # If not relative to cwd, use absolute path
            relative_path = str(path).replace("\\", "/")
            
        # Detect encoding
        encoding = self._detect_encoding(path)
        
        return FileInfo(
            path=path,
            relative_path=relative_path,
            size=size,
            encoding=encoding
        )
        
    def _detect_encoding(self, path: Path) -> str:
        """Detect file encoding"""
        try:
            # Try UTF-8 first (most common)
            with open(path, 'r', encoding='utf-8') as f:
                f.read(1024)  # Read first 1KB to test
            return 'utf-8'
        except UnicodeDecodeError:
            pass
            
        # Fall back to chardet for detection
        try:
            with open(path, 'rb') as f:
                raw_data = f.read(10240)  # Read first 10KB
                result = chardet.detect(raw_data)
                return result.get('encoding', 'utf-8') or 'utf-8'
        except Exception:
            # Last resort
            return 'utf-8'
            
    def _read_file_content(self, file_info: FileInfo) -> str:
        """Read file content with proper encoding"""
        try:
            with open(file_info.path, 'r', encoding=file_info.encoding, errors='replace') as f:
                return f.read()
        except Exception as e:
            return f"Error reading file: {str(e)}"
            
    def _is_extension_allowed(self, extension: str) -> bool:
        """Check if file extension is allowed"""
        allowed_extensions = self.get_file_extensions()
        return extension in allowed_extensions or not extension  # Allow files without extension
        
    def _is_excluded(self, file_path: Path, base_path: Path) -> bool:
        """Check if file should be excluded based on patterns"""
        exclude_patterns = self.get_exclude_patterns()
        
        # Get relative path for pattern matching
        try:
            relative_path = file_path.relative_to(base_path)
        except ValueError:
            relative_path = file_path
            
        path_str = str(relative_path).replace("\\", "/")
        
        # Check each exclude pattern
        for pattern in exclude_patterns:
            if pattern in path_str or file_path.name.startswith(pattern):
                return True
                
        return False
        
    def _calculate_char_count(self):
        """Calculate total character count for all files"""
        total = 0
        for file_info in self.selected_files:
            if file_info.char_count is None:
                try:
                    content = self._read_file_content(file_info)
                    file_info.char_count = len(content)
                except Exception:
                    file_info.char_count = 0
            total += file_info.char_count
            
        self._total_char_count = total
        
    def get_statistics(self) -> Dict:
        """Get detailed statistics about selected files"""
        if not self.selected_files:
            return {
                "file_count": 0,
                "total_size": 0,
                "total_chars": 0,
                "extensions": {},
                "encodings": {},
                "average_file_size": 0
            }
            
        # Calculate statistics
        extensions = {}
        encodings = {}
        total_size = 0
        
        for file_info in self.selected_files:
            # Extension count
            ext = file_info.extension or "no_extension"
            extensions[ext] = extensions.get(ext, 0) + 1
            
            # Encoding count
            encodings[file_info.encoding] = encodings.get(file_info.encoding, 0) + 1
            
            # Size accumulation
            total_size += file_info.size
            
        return {
            "file_count": len(self.selected_files),
            "total_size": total_size,
            "total_chars": self.get_total_char_count(),
            "extensions": extensions,
            "encodings": encodings,
            "average_file_size": total_size // len(self.selected_files) if self.selected_files else 0
        }