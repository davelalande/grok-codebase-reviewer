# core/conversation_logger.py - Session Logging, Cost Tracking

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
import uuid


@dataclass
class LogEntry:
    """Single conversation log entry"""
    timestamp: str
    entry_type: str  # "user", "assistant", "system", "cost", "error"
    content: str
    model: str = ""
    cost: float = 0.0
    tokens_used: Optional[Dict[str, int]] = None
    reasoning_content: str = ""
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)


@dataclass 
class SessionSummary:
    """Summary of a conversation session"""
    session_id: str
    start_time: str
    end_time: str
    model_used: str
    total_cost: float
    total_tokens: int
    message_count: int
    codebase_files: int
    codebase_chars: int
    template_used: str = ""
    success: bool = True
    error_count: int = 0


class ConversationLogger:
    """
    Manages conversation logging with cost tracking and session management.
    Creates permanent records of Grok interactions for reference and budgeting.
    """
    
    def __init__(self, log_directory: Path = None, auto_save: bool = True):
        self.log_directory = log_directory or (Path.home() / ".grok_codebase_reviewer" / "logs")
        self.auto_save = auto_save
        
        # Ensure log directory exists
        self.log_directory.mkdir(parents=True, exist_ok=True)
        
        # Current session
        self.session_id = self.generate_session_id()
        self.session_start = datetime.now()
        self.current_log: List[LogEntry] = []
        
        # Session tracking
        self.total_cost = 0.0
        self.total_tokens = 0
        self.message_count = 0
        self.error_count = 0
        self.model_used = ""
        self.template_used = ""
        self.codebase_info = {"files": 0, "chars": 0}
        
        # Create session file
        self.session_file = self.log_directory / f"session_{self.session_id}.jsonl"
        
        # Initialize session
        self.log_system_message("Session started", {
            "session_id": self.session_id,
            "start_time": self.session_start.isoformat()
        })
        
    def generate_session_id(self) -> str:
        """Generate unique session ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        return f"{timestamp}_{unique_id}"
        
    def log_user_message(self, message: str, template_id: str = "", metadata: Dict[str, Any] = None):
        """Log user message"""
        if template_id:
            self.template_used = template_id
            
        entry = LogEntry(
            timestamp=datetime.now().isoformat(),
            entry_type="user",
            content=message,
            metadata=metadata or {}
        )
        
        self.current_log.append(entry)
        self.message_count += 1
        
        if self.auto_save:
            self._save_entry(entry)
            
    def log_assistant_response(self, content: str, model: str, cost: float = 0.0,
                             tokens_used: Dict[str, int] = None, reasoning_content: str = "",
                             metadata: Dict[str, Any] = None):
        """Log Grok assistant response"""
        self.model_used = model
        self.total_cost += cost
        
        if tokens_used:
            self.total_tokens += tokens_used.get('total_tokens', 0)
            
        entry = LogEntry(
            timestamp=datetime.now().isoformat(),
            entry_type="assistant",
            content=content,
            model=model,
            cost=cost,
            tokens_used=tokens_used,
            reasoning_content=reasoning_content,
            metadata=metadata or {}
        )
        
        self.current_log.append(entry)
        self.message_count += 1
        
        if self.auto_save:
            self._save_entry(entry)
            
    def log_system_message(self, message: str, metadata: Dict[str, Any] = None):
        """Log system message (compilation, errors, etc.)"""
        entry = LogEntry(
            timestamp=datetime.now().isoformat(),
            entry_type="system",
            content=message,
            metadata=metadata or {}
        )
        
        self.current_log.append(entry)
        
        if self.auto_save:
            self._save_entry(entry)
            
    def log_error(self, error_message: str, metadata: Dict[str, Any] = None):
        """Log error message"""
        self.error_count += 1
        
        entry = LogEntry(
            timestamp=datetime.now().isoformat(),
            entry_type="error",
            content=error_message,
            metadata=metadata or {}
        )
        
        self.current_log.append(entry)
        
        if self.auto_save:
            self._save_entry(entry)
            
    def log_cost_breakdown(self, cost_details: Dict[str, Any]):
        """Log detailed cost breakdown"""
        cost_message = self._format_cost_breakdown(cost_details)
        
        entry = LogEntry(
            timestamp=datetime.now().isoformat(),
            entry_type="cost",
            content=cost_message,
            cost=cost_details.get('total_cost', 0.0),
            metadata=cost_details
        )
        
        self.current_log.append(entry)
        
        if self.auto_save:
            self._save_entry(entry)
            
    def set_codebase_info(self, file_count: int, char_count: int):
        """Set codebase information for session tracking"""
        self.codebase_info = {"files": file_count, "chars": char_count}
        
        self.log_system_message(
            f"Codebase compiled: {file_count} files, {char_count:,} characters",
            {"file_count": file_count, "char_count": char_count}
        )
        
    def end_session(self, success: bool = True) -> SessionSummary:
        """End current session and create summary"""
        session_end = datetime.now()
        
        # Create session summary
        summary = SessionSummary(
            session_id=self.session_id,
            start_time=self.session_start.isoformat(),
            end_time=session_end.isoformat(),
            model_used=self.model_used,
            total_cost=self.total_cost,
            total_tokens=self.total_tokens,
            message_count=self.message_count,
            codebase_files=self.codebase_info["files"],
            codebase_chars=self.codebase_info["chars"],
            template_used=self.template_used,
            success=success,
            error_count=self.error_count
        )
        
        # Log session end
        self.log_system_message("Session ended", {
            "success": success,
            "duration_minutes": (session_end - self.session_start).total_seconds() / 60,
            "summary": asdict(summary)
        })
        
        # Save summary file
        summary_file = self.log_directory / f"summary_{self.session_id}.json"
        try:
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(summary), f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save session summary: {e}")
            
        return summary
        
    def get_session_stats(self) -> Dict[str, Any]:
        """Get current session statistics"""
        duration = datetime.now() - self.session_start
        
        return {
            "session_id": self.session_id,
            "duration_minutes": duration.total_seconds() / 60,
            "total_cost": self.total_cost,
            "total_tokens": self.total_tokens,
            "message_count": self.message_count,
            "error_count": self.error_count,
            "model_used": self.model_used,
            "template_used": self.template_used,
            "codebase_files": self.codebase_info["files"],
            "codebase_chars": self.codebase_info["chars"]
        }
        
    def export_conversation(self, format: str = "markdown") -> str:
        """Export conversation in readable format"""
        if format == "markdown":
            return self._export_markdown()
        elif format == "json":
            return self._export_json()
        else:
            raise ValueError(f"Unsupported format: {format}")
            
    def _export_markdown(self) -> str:
        """Export conversation as markdown"""
        lines = []
        lines.append(f"# Grok Conversation - {self.session_id}")
        lines.append(f"**Date:** {self.session_start.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**Model:** {self.model_used}")
        lines.append(f"**Total Cost:** ${self.total_cost:.6f}")
        lines.append(f"**Messages:** {self.message_count}")
        lines.append("")
        
        for entry in self.current_log:
            timestamp = datetime.fromisoformat(entry.timestamp).strftime("%H:%M:%S")
            
            if entry.entry_type == "user":
                lines.append(f"## [{timestamp}] User")
                lines.append(entry.content)
                lines.append("")
                
            elif entry.entry_type == "assistant":
                lines.append(f"## [{timestamp}] Grok ({entry.model})")
                if entry.reasoning_content:
                    lines.append("**Reasoning:**")
                    lines.append(entry.reasoning_content)
                    lines.append("")
                    lines.append("**Response:**")
                lines.append(entry.content)
                if entry.cost > 0:
                    lines.append(f"*Cost: ${entry.cost:.6f}*")
                lines.append("")
                
            elif entry.entry_type == "system":
                lines.append(f"*[{timestamp}] System: {entry.content}*")
                lines.append("")
                
            elif entry.entry_type == "error":
                lines.append(f"**[{timestamp}] Error:** {entry.content}")
                lines.append("")
                
        return "\n".join(lines)
        
    def _export_json(self) -> str:
        """Export conversation as JSON"""
        export_data = {
            "session_id": self.session_id,
            "start_time": self.session_start.isoformat(),
            "stats": self.get_session_stats(),
            "entries": [entry.to_dict() for entry in self.current_log]
        }
        
        return json.dumps(export_data, indent=2)
        
    def _save_entry(self, entry: LogEntry):
        """Save single entry to log file (JSONL format)"""
        try:
            with open(self.session_file, 'a', encoding='utf-8') as f:
                json.dump(entry.to_dict(), f)
                f.write('\n')
        except Exception as e:
            print(f"Warning: Could not save log entry: {e}")
            
    def _format_cost_breakdown(self, cost_details: Dict[str, Any]) -> str:
        """Format cost breakdown for display"""
        lines = ["Cost Breakdown:"]
        
        if 'input_cost' in cost_details:
            lines.append(f"  Input: ${cost_details['input_cost']:.6f}")
        if 'output_cost' in cost_details:
            lines.append(f"  Output: ${cost_details['output_cost']:.6f}")
        if 'reasoning_cost' in cost_details and cost_details['reasoning_cost'] > 0:
            lines.append(f"  Reasoning: ${cost_details['reasoning_cost']:.6f}")
        if 'cached_cost' in cost_details and cost_details['cached_cost'] > 0:
            lines.append(f"  Cached: ${cost_details['cached_cost']:.6f}")
            
        total = cost_details.get('total_cost', 0.0)
        lines.append(f"  Total: ${total:.6f}")
        
        return "\n".join(lines)
        
    @classmethod
    def load_session(cls, session_file: Path) -> 'ConversationLogger':
        """Load an existing session from file"""
        logger = cls(log_directory=session_file.parent, auto_save=False)
        
        try:
            with open(session_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        entry_data = json.loads(line)
                        entry = LogEntry(**entry_data)
                        logger.current_log.append(entry)
                        
                        # Update stats
                        if entry.entry_type in ["user", "assistant"]:
                            logger.message_count += 1
                        if entry.entry_type == "assistant":
                            logger.total_cost += entry.cost
                            if entry.tokens_used:
                                logger.total_tokens += entry.tokens_used.get('total_tokens', 0)
                            if entry.model:
                                logger.model_used = entry.model
                        if entry.entry_type == "error":
                            logger.error_count += 1
                            
        except Exception as e:
            print(f"Warning: Could not load session: {e}")
            
        return logger
        
    @staticmethod
    def get_recent_sessions(log_directory: Path = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Get list of recent sessions"""
        log_dir = log_directory or (Path.home() / ".grok_codebase_reviewer" / "logs")
        
        if not log_dir.exists():
            return []
            
        sessions = []
        
        # Look for summary files
        for summary_file in log_dir.glob("summary_*.json"):
            try:
                with open(summary_file, 'r', encoding='utf-8') as f:
                    summary_data = json.load(f)
                    sessions.append(summary_data)
            except Exception:
                continue
                
        # Sort by start time and limit
        sessions.sort(key=lambda x: x.get('start_time', ''), reverse=True)
        return sessions[:limit]
        
    @staticmethod
    def cleanup_old_logs(log_directory: Path = None, max_files: int = 50):
        """Clean up old log files to prevent disk space issues"""
        log_dir = log_directory or (Path.home() / ".grok_codebase_reviewer" / "logs")
        
        if not log_dir.exists():
            return
            
        # Get all session files
        session_files = list(log_dir.glob("session_*.jsonl"))
        summary_files = list(log_dir.glob("summary_*.json"))
        
        # Sort by modification time
        all_files = session_files + summary_files
        all_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        # Remove old files if we exceed the limit
        if len(all_files) > max_files:
            for old_file in all_files[max_files:]:
                try:
                    old_file.unlink()
                except Exception:
                    pass