# core/__init__.py - Core module initialization

"""
Core module for Grok Codebase Reviewer
Contains business logic, API communication, and data processing
"""

from .file_manager import FileManager, FileInfo
from .grok_client import GrokClient, GrokResponse
from .cost_calculator import CostCalculator, CostEstimate, ModelType
from .code_extractor import CodeExtractor, ExtractedFile, extract_code_from_response
from .conversation_logger import ConversationLogger, LogEntry, SessionSummary
from .submission_handler import SubmissionHandler, SubmissionResult
from .response_handler import ResponseHandler

__all__ = [
    # File management
    'FileManager',
    'FileInfo',
    
    # API client
    'GrokClient',
    'GrokResponse',
    
    # Cost calculation
    'CostCalculator',
    'CostEstimate',
    'ModelType',
    
    # Code extraction
    'CodeExtractor',
    'ExtractedFile',
    'extract_code_from_response',
    
    # Logging
    'ConversationLogger',
    'LogEntry',
    'SessionSummary',
    
    # Submission handling
    'SubmissionHandler',
    'SubmissionResult',
    
    # Response handling
    'ResponseHandler',
]

__version__ = '1.0.0'
