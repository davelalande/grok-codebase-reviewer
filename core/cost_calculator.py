# core/cost_calculator.py - Token Estimation, Pricing Logic

import re
import math
from typing import Dict, Tuple, Optional, List
from dataclasses import dataclass
from enum import Enum


class ModelType(Enum):
    """Available Grok model types with their characteristics"""
    GROK_CODE_FAST_1 = "grok-code-fast-1"
    GROK_4_FAST_REASONING = "grok-4-fast-reasoning"  
    GROK_4_FAST_NON_REASONING = "grok-4-fast-non-reasoning"


@dataclass
class ModelPricing:
    """Pricing information for a specific model"""
    model_id: str
    input_price_per_million: float
    output_price_per_million: float
    reasoning_price_per_million: float
    context_window: int
    supports_reasoning: bool
    
    
@dataclass
class CostEstimate:
    """Cost estimation for a submission"""
    model_id: str
    estimated_input_tokens: int
    estimated_output_tokens: int
    estimated_reasoning_tokens: int
    input_cost: float
    output_cost: float
    reasoning_cost: float
    total_cost: float
    cached_tokens: int = 0
    cached_cost: float = 0.0
    
    def get_breakdown(self) -> Dict[str, float]:
        """Get detailed cost breakdown"""
        breakdown = {
            "input": self.input_cost,
            "output": self.output_cost,
            "total": self.total_cost
        }
        
        if self.reasoning_cost > 0:
            breakdown["reasoning"] = self.reasoning_cost
            
        if self.cached_cost > 0:
            breakdown["cached"] = self.cached_cost
            
        return breakdown


class CostCalculator:
    """
    Calculates token counts and associated costs for Grok API submissions.
    Provides transparent cost estimation for different models and scenarios.
    """
    
    def __init__(self):
        self.model_pricing = self._initialize_pricing()
        
        # Token estimation constants (based on OpenAI's rough guidelines)
        self.CHARS_PER_TOKEN = 4  # Rough average for English text
        self.CODE_TOKEN_MULTIPLIER = 1.2  # Code tends to have more tokens per character
        
    def _initialize_pricing(self) -> Dict[str, ModelPricing]:
        """Initialize pricing information for all models"""
        
        return {
            ModelType.GROK_CODE_FAST_1.value: ModelPricing(
                model_id="grok-code-fast-1",
                input_price_per_million=0.20,
                output_price_per_million=1.50,  # Coding model has higher output cost
                reasoning_price_per_million=0.0,  # No reasoning support
                context_window=256_000,
                supports_reasoning=False
            ),
            ModelType.GROK_4_FAST_REASONING.value: ModelPricing(
                model_id="grok-4-fast-reasoning",
                input_price_per_million=0.20,
                output_price_per_million=0.50,
                reasoning_price_per_million=0.50,  # Reasoning tokens at output rate
                context_window=2_000_000,
                supports_reasoning=True
            ),
            ModelType.GROK_4_FAST_NON_REASONING.value: ModelPricing(
                model_id="grok-4-fast-non-reasoning", 
                input_price_per_million=0.20,
                output_price_per_million=0.50,
                reasoning_price_per_million=0.0,  # No reasoning support
                context_window=2_000_000,
                supports_reasoning=False
            )
        }
        
    def estimate_tokens(self, text: str, is_code: bool = False) -> int:
        """
        Estimate token count for a given text
        
        Args:
            text: The text to estimate tokens for
            is_code: Whether the text is primarily code (affects multiplier)
            
        Returns:
            Estimated token count
        """
        if not text:
            return 0
            
        char_count = len(text)
        
        # Base token estimation
        base_tokens = char_count / self.CHARS_PER_TOKEN
        
        # Apply code multiplier if needed
        if is_code:
            base_tokens *= self.CODE_TOKEN_MULTIPLIER
            
        # Round up to be conservative
        return math.ceil(base_tokens)
        
    def estimate_output_tokens(self, model_id: str, input_tokens: int, 
                             task_type: str = "code_review") -> int:
        """
        Estimate output token count based on model and task type
        
        Args:
            model_id: The model being used
            input_tokens: Number of input tokens
            task_type: Type of task (affects output length)
            
        Returns:
            Estimated output token count
        """
        # Base output ratios by task type
        output_ratios = {
            "code_review": 0.3,      # Reviews are typically 30% of input length
            "bug_fix": 0.4,          # Bug fixes may include corrected code
            "documentation": 0.5,     # Documentation can be substantial
            "refactor": 0.6,         # Refactoring includes new code
            "explain": 0.4,          # Explanations are moderately long
            "security": 0.3,         # Security analysis with specific fixes
            "performance": 0.4,      # Performance analysis with optimizations
            "testing": 0.5,          # Test generation can be substantial
            "custom": 0.3            # Conservative default
        }
        
        ratio = output_ratios.get(task_type, 0.3)
        base_output = input_tokens * ratio
        
        # Model-specific adjustments
        if "reasoning" in model_id:
            # Reasoning models tend to be more verbose
            base_output *= 1.2
            
        # Minimum output (always some response)
        min_output = 100
        
        return max(math.ceil(base_output), min_output)
        
    def estimate_reasoning_tokens(self, model_id: str, input_tokens: int) -> int:
        """
        Estimate reasoning token count for reasoning-capable models
        
        Args:
            model_id: The model being used
            input_tokens: Number of input tokens
            
        Returns:
            Estimated reasoning token count (0 if model doesn't support reasoning)
        """
        pricing = self.model_pricing.get(model_id)
        if not pricing or not pricing.supports_reasoning:
            return 0
            
        # Reasoning tokens are typically 10-30% of input for complex tasks
        reasoning_ratio = 0.2  # Conservative estimate
        base_reasoning = input_tokens * reasoning_ratio
        
        # Minimum reasoning for complex code analysis
        min_reasoning = 50
        
        return max(math.ceil(base_reasoning), min_reasoning)
        
    def calculate_cost(self, model_id: str, message: str, codebase: str, 
                      task_type: str = "code_review", 
                      cached_tokens: int = 0) -> CostEstimate:
        """
        Calculate comprehensive cost estimate for a submission
        
        Args:
            model_id: The model to use
            message: User's message/prompt
            codebase: The compiled codebase
            task_type: Type of task being performed
            cached_tokens: Number of tokens that may be cached
            
        Returns:
            Detailed cost estimate
        """
        pricing = self.model_pricing.get(model_id)
        if not pricing:
            raise ValueError(f"Unknown model: {model_id}")
            
        # Estimate input tokens
        message_tokens = self.estimate_tokens(message, is_code=False)
        codebase_tokens = self.estimate_tokens(codebase, is_code=True)
        total_input_tokens = message_tokens + codebase_tokens
        
        # Check context window limits
        if total_input_tokens > pricing.context_window:
            raise ValueError(
                f"Input too large for {model_id}: {total_input_tokens:,} tokens "
                f"exceeds {pricing.context_window:,} token limit"
            )
            
        # Estimate output and reasoning tokens
        estimated_output = self.estimate_output_tokens(model_id, total_input_tokens, task_type)
        estimated_reasoning = self.estimate_reasoning_tokens(model_id, total_input_tokens)
        
        # Calculate costs
        # Input cost (accounting for potential caching)
        non_cached_input = max(0, total_input_tokens - cached_tokens)
        cached_cost = (cached_tokens / 1_000_000) * 0.05  # Cached tokens at reduced rate
        input_cost = (non_cached_input / 1_000_000) * pricing.input_price_per_million
        
        # Output cost
        output_cost = (estimated_output / 1_000_000) * pricing.output_price_per_million
        
        # Reasoning cost (if applicable)
        reasoning_cost = (estimated_reasoning / 1_000_000) * pricing.reasoning_price_per_million
        
        # Total cost
        total_cost = input_cost + output_cost + reasoning_cost + cached_cost
        
        return CostEstimate(
            model_id=model_id,
            estimated_input_tokens=total_input_tokens,
            estimated_output_tokens=estimated_output,
            estimated_reasoning_tokens=estimated_reasoning,
            input_cost=input_cost,
            output_cost=output_cost,
            reasoning_cost=reasoning_cost,
            total_cost=total_cost,
            cached_tokens=cached_tokens,
            cached_cost=cached_cost
        )
        
    def get_model_info(self, model_id: str) -> Optional[ModelPricing]:
        """Get pricing and capability info for a model"""
        return self.model_pricing.get(model_id)
        
    def get_all_models(self) -> List[ModelPricing]:
        """Get information for all available models"""
        return list(self.model_pricing.values())
        
    def compare_models(self, message: str, codebase: str, 
                      task_type: str = "code_review") -> Dict[str, CostEstimate]:
        """
        Compare costs across all models for the same input
        
        Args:
            message: User's message/prompt
            codebase: The compiled codebase
            task_type: Type of task being performed
            
        Returns:
            Dictionary mapping model_id to cost estimates
        """
        comparisons = {}
        
        for model_id in self.model_pricing.keys():
            try:
                estimate = self.calculate_cost(model_id, message, codebase, task_type)
                comparisons[model_id] = estimate
            except ValueError as e:
                # Model can't handle this input (e.g., too large)
                comparisons[model_id] = None
                
        return comparisons
        
    def format_cost(self, cost: float) -> str:
        """Format cost for display"""
        if cost < 0.001:
            return f"${cost:.6f}"
        elif cost < 0.01:
            return f"${cost:.4f}"
        else:
            return f"${cost:.3f}"
            
    def format_tokens(self, tokens: int) -> str:
        """Format token count for display"""
        if tokens < 1000:
            return f"{tokens}"
        elif tokens < 1_000_000:
            return f"{tokens/1000:.1f}K"
        else:
            return f"{tokens/1_000_000:.1f}M"
            
    def get_task_types(self) -> List[str]:
        """Get list of supported task types for estimation"""
        return [
            "code_review",
            "bug_fix", 
            "documentation",
            "refactor",
            "explain",
            "security",
            "performance", 
            "testing",
            "custom"
        ]
        
    def estimate_session_budget(self, hourly_budget: float, 
                               avg_submission_cost: float,
                               follow_up_ratio: float = 0.3) -> Dict[str, int]:
        """
        Estimate how many submissions fit within a budget
        
        Args:
            hourly_budget: Budget per hour
            avg_submission_cost: Average cost per submission
            follow_up_ratio: Ratio of follow-up questions to initial submissions
            
        Returns:
            Dictionary with budget breakdown
        """
        if avg_submission_cost <= 0:
            return {"submissions": 0, "follow_ups": 0, "total_interactions": 0}
            
        # Account for follow-up costs (typically smaller)
        follow_up_cost = avg_submission_cost * 0.2  # Follow-ups are typically 20% of initial cost
        
        # Calculate total cost per submission cycle
        total_cost_per_cycle = avg_submission_cost + (follow_up_ratio * follow_up_cost)
        
        # Calculate how many cycles fit in budget
        cycles = int(hourly_budget / total_cost_per_cycle)
        
        return {
            "submissions": cycles,
            "follow_ups": int(cycles * follow_up_ratio),
            "total_interactions": cycles + int(cycles * follow_up_ratio),
            "estimated_total_cost": cycles * total_cost_per_cycle
        }