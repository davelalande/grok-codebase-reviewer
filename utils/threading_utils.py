# utils/threading_utils.py - Worker Threads, Progress Callbacks

import threading
import time
import queue
from typing import Callable, Any, Optional, Dict
from dataclasses import dataclass
from enum import Enum
import traceback


class TaskStatus(Enum):
    """Status of a background task"""
    PENDING = "pending"
    RUNNING = "running" 
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class TaskResult:
    """Result of a background task"""
    task_id: str
    status: TaskStatus
    result: Any = None
    error: Optional[Exception] = None
    error_traceback: Optional[str] = None
    progress: float = 0.0
    message: str = ""
    

class BackgroundTask:
    """
    Represents a background task with progress tracking and cancellation support
    """
    
    def __init__(self, task_id: str, target_function: Callable, 
                 args: tuple = (), kwargs: dict = None,
                 progress_callback: Callable = None,
                 completion_callback: Callable = None):
        self.task_id = task_id
        self.target_function = target_function
        self.args = args
        self.kwargs = kwargs or {}
        self.progress_callback = progress_callback
        self.completion_callback = completion_callback
        
        self.status = TaskStatus.PENDING
        self.result = None
        self.error = None
        self.error_traceback = None
        self.progress = 0.0
        self.message = ""
        self.cancelled = threading.Event()
        self.thread: Optional[threading.Thread] = None
        
    def start(self):
        """Start the background task"""
        if self.status != TaskStatus.PENDING:
            raise ValueError(f"Task {self.task_id} is already {self.status.value}")
            
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        
    def cancel(self):
        """Cancel the background task"""
        self.cancelled.set()
        self.status = TaskStatus.CANCELLED
        
    def is_cancelled(self) -> bool:
        """Check if task has been cancelled"""
        return self.cancelled.is_set()
        
    def update_progress(self, progress: float, message: str = ""):
        """Update task progress (called from within task)"""
        self.progress = max(0.0, min(1.0, progress))
        self.message = message
        
        if self.progress_callback:
            try:
                self.progress_callback(self.task_id, self.progress, message)
            except Exception:
                pass  # Don't let callback errors crash the task
                
    def _run(self):
        """Internal method to run the task"""
        try:
            self.status = TaskStatus.RUNNING
            
            # Add progress updater to kwargs if the function expects it
            if 'progress_updater' not in self.kwargs:
                self.kwargs['progress_updater'] = self.update_progress
                
            # Add cancellation checker to kwargs if the function expects it
            if 'is_cancelled' not in self.kwargs:
                self.kwargs['is_cancelled'] = self.is_cancelled
                
            # Run the actual task
            self.result = self.target_function(*self.args, **self.kwargs)
            
            if not self.is_cancelled():
                self.status = TaskStatus.COMPLETED
                self.progress = 1.0
                self.message = "Completed"
            else:
                self.status = TaskStatus.CANCELLED
                
        except Exception as e:
            self.error = e
            self.error_traceback = traceback.format_exc()
            self.status = TaskStatus.FAILED
            self.message = f"Error: {str(e)}"
            
        # Call completion callback
        if self.completion_callback:
            try:
                result = TaskResult(
                    task_id=self.task_id,
                    status=self.status,
                    result=self.result,
                    error=self.error,
                    error_traceback=self.error_traceback,
                    progress=self.progress,
                    message=self.message
                )
                self.completion_callback(result)
            except Exception:
                pass  # Don't let callback errors crash the task


class ThreadManager:
    """
    Manages background tasks with progress tracking and UI integration.
    Ensures non-blocking UI operations for API calls and file operations.
    """
    
    def __init__(self):
        self.tasks: Dict[str, BackgroundTask] = {}
        self.task_counter = 0
        self.shutdown_event = threading.Event()
        
    def submit_task(self, target_function: Callable, 
                   args: tuple = (), kwargs: dict = None,
                   task_name: str = None,
                   progress_callback: Callable = None,
                   completion_callback: Callable = None) -> str:
        """
        Submit a task for background execution
        
        Args:
            target_function: Function to execute
            args: Arguments for the function
            kwargs: Keyword arguments for the function
            task_name: Optional name for the task
            progress_callback: Callback for progress updates (task_id, progress, message)
            completion_callback: Callback when task completes (TaskResult)
            
        Returns:
            Task ID for tracking
        """
        self.task_counter += 1
        task_id = task_name or f"task_{self.task_counter}"
        
        task = BackgroundTask(
            task_id=task_id,
            target_function=target_function,
            args=args,
            kwargs=kwargs,
            progress_callback=progress_callback,
            completion_callback=completion_callback
        )
        
        self.tasks[task_id] = task
        task.start()
        
        return task_id
        
    def cancel_task(self, task_id: str) -> bool:
        """Cancel a task by ID"""
        task = self.tasks.get(task_id)
        if task:
            task.cancel()
            return True
        return False
        
    def get_task_status(self, task_id: str) -> Optional[TaskResult]:
        """Get current status of a task"""
        task = self.tasks.get(task_id)
        if not task:
            return None
            
        return TaskResult(
            task_id=task_id,
            status=task.status,
            result=task.result,
            error=task.error,
            error_traceback=task.error_traceback,
            progress=task.progress,
            message=task.message
        )
        
    def wait_for_task(self, task_id: str, timeout: float = None) -> Optional[TaskResult]:
        """Wait for a task to complete"""
        task = self.tasks.get(task_id)
        if not task or not task.thread:
            return None
            
        task.thread.join(timeout)
        return self.get_task_status(task_id)
        
    def cleanup_completed_tasks(self):
        """Remove completed/failed/cancelled tasks from memory"""
        completed_statuses = {TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED}
        
        to_remove = [
            task_id for task_id, task in self.tasks.items()
            if task.status in completed_statuses
        ]
        
        for task_id in to_remove:
            del self.tasks[task_id]
            
    def get_active_tasks(self) -> Dict[str, TaskResult]:
        """Get status of all active tasks"""
        active_statuses = {TaskStatus.PENDING, TaskStatus.RUNNING}
        
        return {
            task_id: self.get_task_status(task_id)
            for task_id, task in self.tasks.items()
            if task.status in active_statuses
        }
        
    def cancel_all_tasks(self):
        """Cancel all running tasks"""
        for task in self.tasks.values():
            if task.status in {TaskStatus.PENDING, TaskStatus.RUNNING}:
                task.cancel()
                
    def shutdown(self, timeout: float = 5.0):
        """Shutdown the thread manager and wait for tasks to complete"""
        self.shutdown_event.set()
        self.cancel_all_tasks()
        
        # Wait for tasks to finish
        start_time = time.time()
        while time.time() - start_time < timeout:
            active_tasks = [
                task for task in self.tasks.values()
                if task.thread and task.thread.is_alive()
            ]
            
            if not active_tasks:
                break
                
            time.sleep(0.1)
            
        # Force cleanup
        self.tasks.clear()


# Global thread manager instance
_thread_manager = ThreadManager()


def get_thread_manager() -> ThreadManager:
    """Get the global thread manager instance"""
    return _thread_manager


def run_in_background(target_function: Callable, 
                     args: tuple = (), kwargs: dict = None,
                     task_name: str = None,
                     progress_callback: Callable = None,
                     completion_callback: Callable = None) -> str:
    """
    Convenience function to run a function in the background
    
    Args:
        target_function: Function to execute
        args: Arguments for the function
        kwargs: Keyword arguments for the function
        task_name: Optional name for the task
        progress_callback: Callback for progress updates
        completion_callback: Callback when task completes
        
    Returns:
        Task ID for tracking
    """
    return _thread_manager.submit_task(
        target_function=target_function,
        args=args,
        kwargs=kwargs,
        task_name=task_name,
        progress_callback=progress_callback,
        completion_callback=completion_callback
    )


def create_progress_updater():
    """
    Create a progress updater function for long-running tasks.
    Returns a function that can be called with (progress, message).
    """
    def progress_updater(progress: float, message: str = ""):
        # This gets replaced with actual progress callback when task runs
        pass
    
    return progress_updater


def create_cancellation_checker():
    """
    Create a cancellation checker function for long-running tasks.
    Returns a function that returns True if the task should be cancelled.
    """
    def is_cancelled() -> bool:
        # This gets replaced with actual cancellation checker when task runs
        return False
    
    return is_cancelled


# Example task functions that work with the threading system

def example_api_call(url: str, data: dict, 
                    progress_updater: Callable = None,
                    is_cancelled: Callable = None) -> dict:
    """
    Example of how to structure a function for background execution
    """
    if progress_updater:
        progress_updater(0.0, "Preparing request...")
    
    # Simulate preparation
    time.sleep(0.5)
    
    if is_cancelled and is_cancelled():
        return None
        
    if progress_updater:
        progress_updater(0.3, "Sending request...")
        
    # Simulate API call
    time.sleep(1.0)
    
    if is_cancelled and is_cancelled():
        return None
        
    if progress_updater:
        progress_updater(0.8, "Processing response...")
        
    # Simulate response processing
    time.sleep(0.5)
    
    if progress_updater:
        progress_updater(1.0, "Complete")
        
    return {"status": "success", "data": "example_response"}


def example_file_operation(file_paths: list,
                          progress_updater: Callable = None,
                          is_cancelled: Callable = None) -> dict:
    """
    Example of file operation with progress tracking
    """
    total_files = len(file_paths)
    processed_files = []
    
    for i, file_path in enumerate(file_paths):
        if is_cancelled and is_cancelled():
            break
            
        if progress_updater:
            progress = i / total_files
            progress_updater(progress, f"Processing {file_path}...")
            
        # Simulate file processing
        time.sleep(0.1)
        processed_files.append(file_path)
        
    if progress_updater:
        progress_updater(1.0, f"Processed {len(processed_files)} files")
        
    return {"processed_files": processed_files, "total": len(processed_files)}