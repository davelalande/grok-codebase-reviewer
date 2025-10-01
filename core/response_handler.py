# core/response_handler.py - Processes and formats Grok API responses

"""
Response Handler for Grok API
Processes responses, extracts information, and formats for display
"""

from typing import Dict, List, Any, Optional
from datetime import datetime


class ResponseHandler:
    """
    Handles processing and formatting of Grok API responses.
    Separates response processing from UI logic.
    """
    
    def __init__(self, logger=None):
        self.response_history: List[Dict[str, Any]] = []
        self.logger = logger  # Optional logger reference
    
    def process_success(self, result) -> Dict[str, Any]:
        """
        Process a successful response
        
        Args:
            result: SubmissionResult object
            
        Returns:
            Dict with formatted response data
        """
        processed = {
            "success": True,
            "timestamp": result.timestamp.isoformat(),
            "response_text": result.response_text,
            "reasoning_content": result.reasoning_content,
            "usage": result.usage,
            "cost": result.cost,
            "response_time": result.response_time,
            "extracted_files": result.extracted_files,
            "has_reasoning": bool(result.reasoning_content),
            "has_files": len(result.extracted_files) > 0,
            "stats": self._extract_stats(result)
        }
        
        # Add to history
        self.response_history.append(processed)
        
        return processed
    
    def process_error(self, result) -> Dict[str, Any]:
        """
        Process an error response
        
        Args:
            result: SubmissionResult object with error
            
        Returns:
            Dict with formatted error data
        """
        processed = {
            "success": False,
            "timestamp": result.timestamp.isoformat(),
            "error": result.error,
            "error_type": self._classify_error(result.error)
        }
        
        # Add to history
        self.response_history.append(processed)
        
        return processed
    
    def format_for_display(self, processed: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Format processed response for display in UI
        
        Returns:
            List of message dicts with {type, content, metadata}
        """
        messages = []
        
        if processed["success"]:
            # Reasoning message (if available)
            if processed["has_reasoning"]:
                messages.append({
                    "type": "reasoning",
                    "content": f"🧠 Reasoning: {processed['reasoning_content'][:500]}..."
                        if len(processed['reasoning_content']) > 500 
                        else f"🧠 Reasoning: {processed['reasoning_content']}",
                    "metadata": {"full_reasoning": processed["reasoning_content"]}
                })
            
            # Main response
            messages.append({
                "type": "assistant",
                "content": processed["response_text"],
                "metadata": {
                    "cost": processed["cost"],
                    "response_time": processed["response_time"]
                }
            })
            
            # Stats message
            stats = processed["stats"]
            stats_text = (
                f"📊 Tokens: {stats['total_tokens']:,} | "
                f"Time: {stats['response_time']:.1f}s | "
                f"Cost: ${stats['cost']:.6f}"
            )
            messages.append({
                "type": "system",
                "content": stats_text,
                "metadata": stats
            })
            
            # Files extracted message
            if processed["has_files"]:
                file_count = len(processed["extracted_files"])
                messages.append({
                    "type": "system",
                    "content": f"📁 Extracted {file_count} code file(s). Use 'Save Files' to download them.",
                    "metadata": {"files": processed["extracted_files"]}
                })
        else:
            # Error message
            messages.append({
                "type": "error",
                "content": f"❌ Error: {processed['error']}",
                "metadata": {"error_type": processed["error_type"]}
            })
        
        return messages
    
    def _extract_stats(self, result) -> Dict[str, Any]:
        """Extract statistics from result"""
        usage = result.usage or {}
        
        return {
            "total_tokens": usage.get('total_tokens', 0),
            "input_tokens": usage.get('prompt_tokens', 0),
            "output_tokens": usage.get('completion_tokens', 0),
            "reasoning_tokens": usage.get('reasoning_tokens', 0),
            "cost": result.cost,
            "response_time": result.response_time,
            "timestamp": result.timestamp.isoformat()
        }
    
    def _classify_error(self, error_message: str) -> str:
        """Classify error type for better handling"""
        if not error_message:
            return "unknown"
        
        error_lower = error_message.lower()
        
        if "timeout" in error_lower:
            return "timeout"
        elif "connection" in error_lower:
            return "connection"
        elif "401" in error_lower or "unauthorized" in error_lower:
            return "auth"
        elif "429" in error_lower or "rate limit" in error_lower:
            return "rate_limit"
        elif "500" in error_lower or "502" in error_lower or "503" in error_lower:
            return "server_error"
        elif "cancelled" in error_lower:
            return "cancelled"
        else:
            return "unknown"
    
    def get_response_summary(self, processed: Dict[str, Any]) -> str:
        """
        Generate a brief summary of the response
        
        Returns:
            Summary string for display
        """
        if processed["success"]:
            response_text = processed["response_text"]
            word_count = len(response_text.split())
            char_count = len(response_text)
            
            summary = f"Response: {word_count} words, {char_count:,} characters"
            
            if processed["has_files"]:
                file_count = len(processed["extracted_files"])
                summary += f", {file_count} file(s) extracted"
            
            return summary
        else:
            return f"Error: {processed['error'][:100]}"
    
    def get_history_stats(self) -> Dict[str, Any]:
        """Get statistics about response history"""
        total_responses = len(self.response_history)
        successful = sum(1 for r in self.response_history if r.get("success"))
        failed = total_responses - successful
        
        total_cost = sum(r.get("cost", 0) for r in self.response_history if r.get("success"))
        total_tokens = sum(r.get("stats", {}).get("total_tokens", 0) for r in self.response_history if r.get("success"))
        
        avg_response_time = 0
        if successful > 0:
            response_times = [r.get("response_time", 0) for r in self.response_history if r.get("success")]
            avg_response_time = sum(response_times) / len(response_times)
        
        return {
            "total_responses": total_responses,
            "successful": successful,
            "failed": failed,
            "total_cost": total_cost,
            "total_tokens": total_tokens,
            "avg_response_time": avg_response_time
        }
    
    def clear_history(self):
        """Clear response history"""
        self.response_history.clear()
    
    def export_history(self) -> List[Dict[str, Any]]:
        """Export response history for logging"""
        return self.response_history.copy()