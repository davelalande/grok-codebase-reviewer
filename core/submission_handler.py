# core/submission_handler.py - Handles all Grok API submission logic

"""
Submission Handler for Grok API
Manages the complete submission workflow including validation, cost calculation,
confirmation dialogs, and API communication.
"""

import threading
import time
import requests
from typing import Dict, Any, Optional, Callable
from datetime import datetime

from core.cost_calculator import CostCalculator
from core.code_extractor import extract_code_from_response
from core.conversation_logger import ConversationLogger
from ui.dialogs import show_cost_confirmation


class SubmissionResult:
    """Result of a Grok API submission"""
    def __init__(self, success: bool, **kwargs):
        self.success = success
        self.response_text = kwargs.get('response_text', '')
        self.reasoning_content = kwargs.get('reasoning_content', '')
        self.usage = kwargs.get('usage', {})
        self.cost = kwargs.get('cost', 0.0)
        self.response_time = kwargs.get('response_time', 0.0)
        self.error = kwargs.get('error', None)
        self.extracted_files = kwargs.get('extracted_files', [])
        self.timestamp = datetime.now()


class SubmissionHandler:
    """
    Handles all Grok API submission logic.
    Separates submission concerns from UI logic.
    """
    
    def __init__(self, settings, on_progress: Callable = None, on_complete: Callable = None):
        """
        Initialize submission handler
        
        Args:
            settings: Settings object for API key access
            on_progress: Callback for progress updates (progress, message)
            on_complete: Callback when submission completes (SubmissionResult)
        """
        self.settings = settings
        self.on_progress = on_progress
        self.on_complete = on_complete
        self.cost_calculator = CostCalculator()
        
        # API configuration
        self.base_url = "https://api.x.ai/v1"
        
        # State
        self.current_thread: Optional[threading.Thread] = None
        self.cancelled = threading.Event()
        
        # Initialize logger
        log_dir = settings.get_log_directory() if settings else None
        self.logger = ConversationLogger(log_directory=log_dir, auto_save=True)
        
    def validate_submission(self, codebase: str, message: str, model: str) -> tuple[bool, str]:
        """
        Validate submission parameters
        
        Returns:
            (is_valid, error_message)
        """
        # Check codebase
        if not codebase or not codebase.strip():
            return False, "No codebase compiled. Please compile your codebase first."
        
        # Check message
        if not message or not message.strip():
            return False, "No message provided. Please enter a message or select a template."
        
        # Check message length (minimum)
        if len(message.strip()) < 10:
            return False, "Message is too short. Please provide more detail."
        
        # Check API key
        api_key = self.settings.get_api_key() if self.settings else ""
        if not api_key or len(api_key) < 10:
            return False, "Invalid API key. Please configure your Grok API key first."
        
        # Check model
        if not model:
            return False, "No model selected. Please select a model."
        
        # Check codebase size (rough limit - 2M tokens ~8M chars)
        if len(codebase) > 8_000_000:
            return False, f"Codebase too large: {len(codebase):,} characters. Maximum is ~8M characters."
        
        return True, ""
    
    def calculate_costs(self, codebase: str, message: str, model: str) -> Optional[Any]:
        """
        Calculate cost estimate for submission
        
        Returns:
            CostEstimate object or None if calculation fails
        """
        try:
            # Determine task type from message
            message_lower = message.lower()
            if "bug" in message_lower or "fix" in message_lower:
                task_type = "bug_fix"
            elif "test" in message_lower:
                task_type = "testing"
            elif "document" in message_lower:
                task_type = "documentation"
            elif "refactor" in message_lower:
                task_type = "refactor"
            elif "security" in message_lower:
                task_type = "security"
            elif "performance" in message_lower or "optimi" in message_lower:
                task_type = "performance"
            else:
                task_type = "code_review"
            
            cost_estimate = self.cost_calculator.calculate_cost(
                model_id=model,
                message=message,
                codebase=codebase,
                task_type=task_type
            )
            
            return cost_estimate
            
        except Exception as e:
            print(f"Cost calculation error: {e}")
            return None
    
    def show_cost_dialog(self, parent, cost_estimate, message: str, codebase_stats: Dict) -> bool:
        """
        Show cost confirmation dialog
        
        Returns:
            True if user confirmed, False if cancelled
        """
        try:
            confirmed = show_cost_confirmation(
                parent=parent,
                cost_estimate=cost_estimate,
                message_preview=message[:200],
                codebase_stats=codebase_stats
            )
            return confirmed
        except Exception as e:
            print(f"Dialog error: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def submit(self, codebase: str, message: str, model: str, request_files: bool = False) -> SubmissionResult:
        """
        Submit to Grok API (blocking call - should be run in thread)
        
        Args:
            codebase: Compiled codebase content
            message: User message/prompt
            model: Model ID to use
            request_files: Whether to request corrected files
            
        Returns:
            SubmissionResult object
        """
        # Reset cancellation flag
        self.cancelled.clear()
        
        # Log user message
        self.logger.log_user_message(
            message, 
            metadata={"model": model, "request_files": request_files}
        )
        
        # Get API key
        api_key = self.settings.get_api_key() if self.settings else ""
        
        # Build headers
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Progress update
        if self.on_progress:
            self.on_progress(0.1, "Preparing request...")
        
        # Check cancellation
        if self.cancelled.is_set():
            return SubmissionResult(success=False, error="Cancelled by user")
        
        # Build messages
        messages = [
            {
                "role": "system",
                "content": f"You are a code review assistant. Here is the codebase to analyze:\n\n{codebase}"
            },
            {
                "role": "user",
                "content": message
            }
        ]
        
        # Build payload
        payload = {
            "messages": messages,
            "model": model,
            "stream": False,
            "temperature": 0.7
        }
        
        # Progress update
        if self.on_progress:
            self.on_progress(0.3, "Sending request to Grok...")
        
        # Check cancellation
        if self.cancelled.is_set():
            return SubmissionResult(success=False, error="Cancelled by user")
        
        # Send request
        try:
            start_time = time.time()
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=120
            )
            
            response_time = time.time() - start_time
            
            # Progress update
            if self.on_progress:
                self.on_progress(0.8, "Processing response...")
            
            # Check cancellation
            if self.cancelled.is_set():
                return SubmissionResult(success=False, error="Cancelled by user")
            
            # Process response
            if response.status_code == 200:
                result = response.json()
                
                # Extract content
                response_data = result.get('choices', [{}])[0].get('message', {})
                response_text = response_data.get('content', 'No response')
                reasoning_content = response_data.get('reasoning_content', '')
                
                # Get usage stats
                usage = result.get('usage', {})
                
                # Calculate actual cost (use estimate for now)
                # In production, calculate from actual usage
                total_tokens = usage.get('total_tokens', 0)
                estimated_cost = (total_tokens / 1_000_000) * 0.20  # Rough estimate
                
                # Log assistant response
                self.logger.log_assistant_response(
                    content=response_text,
                    model=model,
                    cost=estimated_cost,
                    tokens_used=usage,
                    reasoning_content=reasoning_content
                )
                
                # Extract code files if requested
                extracted_files = []
                if request_files and response_text:
                    try:
                        extracted_files = extract_code_from_response(response_text)
                    except Exception as e:
                        print(f"Code extraction error: {e}")
                
                # Progress complete
                if self.on_progress:
                    self.on_progress(1.0, "Complete!")
                
                return SubmissionResult(
                    success=True,
                    response_text=response_text,
                    reasoning_content=reasoning_content,
                    usage=usage,
                    cost=estimated_cost,
                    response_time=response_time,
                    extracted_files=extracted_files
                )
            else:
                # API error
                error_msg = f"API Error {response.status_code}: {response.text[:200]}"
                self.logger.log_error(error_msg)
                return SubmissionResult(success=False, error=error_msg)
                
        except requests.exceptions.Timeout:
            error_msg = "Request timed out. Please try again."
            self.logger.log_error(error_msg)
            return SubmissionResult(success=False, error=error_msg)
            
        except requests.exceptions.ConnectionError:
            error_msg = "Connection error. Please check your internet connection."
            self.logger.log_error(error_msg)
            return SubmissionResult(success=False, error=error_msg)
            
        except Exception as e:
            error_msg = f"Request failed: {str(e)}"
            self.logger.log_error(error_msg)
            return SubmissionResult(success=False, error=error_msg)
    
    def submit_async(self, codebase: str, message: str, model: str, request_files: bool = False):
        """
        Submit to Grok API asynchronously
        
        Uses threading to avoid blocking UI
        Calls on_complete callback when done
        """
        def run_submission():
            result = self.submit(codebase, message, model, request_files)
            
            if self.on_complete:
                self.on_complete(result)
        
        # Cancel any existing submission
        self.cancel()
        
        # Start new thread
        self.current_thread = threading.Thread(target=run_submission, daemon=True)
        self.current_thread.start()
    
    def cancel(self):
        """Cancel current submission"""
        self.cancelled.set()
        
        # Wait for thread to finish (with timeout)
        if self.current_thread and self.current_thread.is_alive():
            self.current_thread.join(timeout=2.0)
    
    def is_busy(self) -> bool:
        """Check if a submission is in progress"""
        return self.current_thread is not None and self.current_thread.is_alive()
    
    def get_logger(self) -> ConversationLogger:
        """Get the conversation logger instance"""
        return self.logger