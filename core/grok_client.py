# core/grok_client.py - Grok API Communication, Model Management

import requests
import json
import time
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
import threading
from datetime import datetime


@dataclass
class GrokResponse:
    """Response from Grok API"""
    success: bool
    content: str = ""
    reasoning_content: str = ""
    usage: Optional[Dict[str, int]] = None
    model: str = ""
    error: Optional[str] = None
    response_time: float = 0.0
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class GrokClient:
    """
    Handles communication with Grok API (xAI).
    Supports rate limiting, error handling, and conversation context.
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.base_url = "https://api.x.ai/v1"
        self.session = requests.Session()
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 1.0  # Minimum seconds between requests
        self.rate_limit_lock = threading.Lock()
        
        # Request tracking
        self.request_count = 0
        self.total_cost = 0.0
        
        # Configure session headers
        self.update_headers()
        
    def update_headers(self):
        """Update session headers with current API key"""
        if self.api_key:
            self.session.headers.update({
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "GrokCodebaseReviewer/1.0"
            })
            
    def set_api_key(self, api_key: str):
        """Update API key"""
        self.api_key = api_key
        self.update_headers()
        
    def test_connection(self) -> bool:
        """Test API connection and key validity"""
        try:
            response = self.session.get(
                f"{self.base_url}/models",
                timeout=10
            )
            return response.status_code == 200
        except Exception:
            return False
            
    def get_available_models(self) -> List[Dict[str, Any]]:
        """Get list of available models"""
        try:
            response = self.session.get(
                f"{self.base_url}/models",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('data', [])
            else:
                return []
                
        except Exception:
            return []
            
    def send_message(self, 
                    message: str,
                    model: str = "grok-code-fast-1",
                    conversation_history: List[Dict[str, str]] = None,
                    temperature: float = 0.7,
                    max_tokens: Optional[int] = None,
                    progress_callback: Callable = None,
                    cancellation_checker: Callable = None) -> GrokResponse:
        """
        Send a message to Grok API
        
        Args:
            message: The user message
            model: Model to use
            conversation_history: Previous messages for context
            temperature: Response randomness (0-1)
            max_tokens: Maximum response tokens
            progress_callback: Function to call with progress updates
            cancellation_checker: Function to check if request should be cancelled
            
        Returns:
            GrokResponse object with results
        """
        
        if progress_callback:
            progress_callback(0.1, "Preparing request...")
            
        # Check for cancellation
        if cancellation_checker and cancellation_checker():
            return GrokResponse(success=False, error="Request cancelled")
            
        # Build messages array
        messages = conversation_history or []
        messages.append({"role": "user", "content": message})
        
        # Prepare request payload
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "stream": False
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
            
        # Rate limiting
        with self.rate_limit_lock:
            time_since_last = time.time() - self.last_request_time
            if time_since_last < self.min_request_interval:
                sleep_time = self.min_request_interval - time_since_last
                if progress_callback:
                    progress_callback(0.2, f"Rate limiting: waiting {sleep_time:.1f}s...")
                time.sleep(sleep_time)
                
        if progress_callback:
            progress_callback(0.3, "Sending request to Grok...")
            
        # Check for cancellation before sending
        if cancellation_checker and cancellation_checker():
            return GrokResponse(success=False, error="Request cancelled")
            
        # Send request
        start_time = time.time()
        
        try:
            response = self.session.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=120  # 2 minutes timeout
            )
            
            response_time = time.time() - start_time
            
            with self.rate_limit_lock:
                self.last_request_time = time.time()
                self.request_count += 1
                
            if progress_callback:
                progress_callback(0.8, "Processing response...")
                
            # Check for cancellation before processing
            if cancellation_checker and cancellation_checker():
                return GrokResponse(success=False, error="Request cancelled")
                
            # Process response
            if response.status_code == 200:
                data = response.json()
                
                # Extract content
                choices = data.get('choices', [])
                if choices:
                    message_data = choices[0].get('message', {})
                    content = message_data.get('content', '')
                    reasoning_content = message_data.get('reasoning_content', '')
                else:
                    content = ""
                    reasoning_content = ""
                    
                # Extract usage info
                usage = data.get('usage', {})
                
                # Calculate cost if usage is available
                if usage:
                    total_tokens = usage.get('total_tokens', 0)
                    # Rough cost calculation - this should use the cost calculator
                    estimated_cost = (total_tokens / 1_000_000) * 0.20  # Rough estimate
                    self.total_cost += estimated_cost
                    
                if progress_callback:
                    progress_callback(1.0, "Response received")
                    
                return GrokResponse(
                    success=True,
                    content=content,
                    reasoning_content=reasoning_content,
                    usage=usage,
                    model=model,
                    response_time=response_time
                )
                
            else:
                # Handle API errors
                error_msg = f"API Error {response.status_code}"
                try:
                    error_data = response.json()
                    if 'error' in error_data:
                        error_msg += f": {error_data['error'].get('message', 'Unknown error')}"
                except:
                    error_msg += f": {response.text[:200]}"
                    
                return GrokResponse(
                    success=False,
                    error=error_msg,
                    response_time=response_time,
                    model=model
                )
                
        except requests.exceptions.Timeout:
            return GrokResponse(
                success=False,
                error="Request timed out. Please try again.",
                response_time=time.time() - start_time,
                model=model
            )
            
        except requests.exceptions.ConnectionError:
            return GrokResponse(
                success=False,
                error="Connection error. Please check your internet connection.",
                response_time=time.time() - start_time,
                model=model
            )
            
        except requests.exceptions.RequestException as e:
            return GrokResponse(
                success=False,
                error=f"Request failed: {str(e)}",
                response_time=time.time() - start_time,
                model=model
            )
            
        except Exception as e:
            return GrokResponse(
                success=False,
                error=f"Unexpected error: {str(e)}",
                response_time=time.time() - start_time,
                model=model
            )
            
    def send_follow_up(self,
                      message: str,
                      conversation_history: List[Dict[str, str]],
                      model: str = "grok-code-fast-1",
                      progress_callback: Callable = None,
                      cancellation_checker: Callable = None) -> GrokResponse:
        """
        Send a follow-up message in an existing conversation
        
        Args:
            message: Follow-up message
            conversation_history: Full conversation history including previous responses
            model: Model to use (should match previous messages)
            progress_callback: Progress callback function
            cancellation_checker: Cancellation check function
            
        Returns:
            GrokResponse object
        """
        
        return self.send_message(
            message=message,
            model=model,
            conversation_history=conversation_history,
            temperature=0.7,
            progress_callback=progress_callback,
            cancellation_checker=cancellation_checker
        )
        
    def estimate_cost(self, message: str, conversation_history: List[Dict[str, str]] = None) -> float:
        """
        Estimate cost for a message (rough calculation)
        Note: This should use the proper cost calculator
        """
        
        # Calculate total input length
        total_chars = len(message)
        if conversation_history:
            for msg in conversation_history:
                total_chars += len(msg.get('content', ''))
                
        # Rough token estimation (4 chars per token)
        estimated_tokens = total_chars / 4
        
        # Rough cost (input + estimated output)
        estimated_input_cost = (estimated_tokens / 1_000_000) * 0.20
        estimated_output_cost = (estimated_tokens * 0.3 / 1_000_000) * 0.50  # Assume 30% output
        
        return estimated_input_cost + estimated_output_cost
        
    def get_stats(self) -> Dict[str, Any]:
        """Get client statistics"""
        return {
            "requests_made": self.request_count,
            "total_estimated_cost": self.total_cost,
            "api_key_configured": bool(self.api_key),
            "last_request_time": self.last_request_time
        }
        
    def reset_stats(self):
        """Reset statistics"""
        self.request_count = 0
        self.total_cost = 0.0
        
    def close(self):
        """Close the session"""
        self.session.close()


# Convenience functions for common operations

def create_grok_client(api_key: str) -> GrokClient:
    """Create and configure a Grok client"""
    return GrokClient(api_key)


def test_grok_connection(api_key: str) -> bool:
    """Test if API key works"""
    client = GrokClient(api_key)
    result = client.test_connection()
    client.close()
    return result


def get_grok_models(api_key: str) -> List[Dict[str, Any]]:
    """Get available models"""
    client = GrokClient(api_key)
    models = client.get_available_models()
    client.close()
    return models