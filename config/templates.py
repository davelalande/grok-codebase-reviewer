# config/templates.py - Prompt Templates (UPDATED FOR RADIO BUTTONS)

from typing import Dict, Any, List
from dataclasses import dataclass


@dataclass
class PromptTemplate:
    """
    Represents a prompt template with metadata
    UPDATED: Now uses file_request_mode instead of boolean
    """
    name: str
    prompt: str
    file_request_mode: str  # "standard", "code_only", or "code_todo"
    description: str
    tags: List[str]
    model_preference: str = "grok-code-fast-1"
    
    # Backward compatibility property
    @property
    def request_files(self) -> bool:
        """Backward compatibility: returns True if mode is not standard"""
        return self.file_request_mode != "standard"
    
    def get_full_prompt(self, file_request_mode_override: str = None) -> str:
        """
        Get the complete prompt with file request instructions if needed
        
        UPDATED: Now supports three modes instead of boolean
        """
        base_prompt = self.prompt
        
        # Use override if provided, otherwise use template default
        mode = file_request_mode_override if file_request_mode_override is not None else self.file_request_mode
        
        if mode == "standard":
            # No additional instructions
            return base_prompt
            
        elif mode == "code_only":
            # Request formatted code files only
            code_only_suffix = """

IMPORTANT: When suggesting changes, please provide the complete, corrected files in properly formatted code blocks with filenames. Use this format:

```python
# tools/json_to_chart/cli.py
def corrected_function():
    # Your improvements here
    pass
```

Only include files that need changes. Format code with proper indentation and include all necessary imports."""
            return base_prompt + code_only_suffix
            
        elif mode == "code_todo":
            # Request code files + implementation checklist
            code_todo_suffix = """

IMPORTANT: Please provide TWO things:

1. **Complete, corrected files** in properly formatted code blocks with filenames:

```python
# tools/json_to_chart/cli.py
def corrected_function():
    # Your improvements here
    pass
```

2. **Implementation Checklist** - A detailed todo list for any changes that require manual steps, configuration updates, or multi-file coordination. Format as:

**Implementation Checklist:**
- [ ] Step 1: Brief description
- [ ] Step 2: Brief description
- [ ] Step 3: Brief description

Only include files that need changes. Format code with proper indentation and include all necessary imports."""
            return base_prompt + code_todo_suffix
        
        else:
            # Unknown mode - treat as standard
            return base_prompt


class TemplateManager:
    """
    Manages prompt templates for different types of code analysis
    """
    
    def __init__(self):
        self.templates = self._initialize_templates()
        
    def _initialize_templates(self) -> Dict[str, PromptTemplate]:
        """Initialize the built-in prompt templates"""
        
        templates = {}
        
        # Code Review Template
        templates["code_review"] = PromptTemplate(
            name="Code Review",
            prompt="Please review this codebase for potential improvements, bugs, and best practices. Focus on:\n\n- Code quality and readability\n- Performance optimizations\n- Security considerations\n- Best practices adherence\n- Potential bugs or edge cases\n\nProvide specific, actionable feedback with explanations.",
            file_request_mode="standard",  # Just analysis, no code
            description="General code review and suggestions",
            tags=["review", "quality", "best-practices"],
            model_preference="grok-4-fast-reasoning"
        )
        
        # Bug Fix Template
        templates["bug_fix"] = PromptTemplate(
            name="Bug Fix",
            prompt="Please identify and fix any bugs in this codebase. Look for:\n\n- Logic errors\n- Runtime exceptions\n- Edge case handling\n- Type mismatches\n- Resource leaks\n- Concurrency issues\n\nFor each bug found, explain the issue and provide the corrected code.",
            file_request_mode="code_only",  # Return fixed code
            description="Find and fix bugs with corrected code",
            tags=["bugs", "fixes", "debugging"],
            model_preference="grok-code-fast-1"
        )
        
        # Performance Optimization Template
        templates["performance"] = PromptTemplate(
            name="Performance Optimization",
            prompt="Please analyze this code for performance improvements and optimization opportunities. Consider:\n\n- Algorithm efficiency (time/space complexity)\n- Database query optimization\n- Memory usage patterns\n- I/O operations\n- Caching opportunities\n- Concurrent processing potential\n\nProvide optimized versions with performance impact explanations.",
            file_request_mode="code_only",  # Return optimized code
            description="Optimize code with improved versions",
            tags=["performance", "optimization", "efficiency"],
            model_preference="grok-4-fast-reasoning"
        )
        
        # Security Analysis Template
        templates["security"] = PromptTemplate(
            name="Security Analysis",
            prompt="Please analyze this codebase for security vulnerabilities and provide fixes. Check for:\n\n- Input validation issues\n- SQL injection vulnerabilities\n- XSS vulnerabilities\n- Authentication/authorization flaws\n- Data exposure risks\n- Cryptographic weaknesses\n- Dependency vulnerabilities\n\nProvide secure implementations for any issues found.",
            file_request_mode="code_todo",  # Return code + checklist for security steps
            description="Security review with patched code",
            tags=["security", "vulnerabilities", "patches"],
            model_preference="grok-4-fast-reasoning"
        )
        
        # Documentation Template
        templates["documentation"] = PromptTemplate(
            name="Add Documentation",
            prompt="Please add comprehensive documentation and docstrings to this codebase. Include:\n\n- Function/class docstrings with parameters and return values\n- Type hints where appropriate\n- Inline comments for complex logic\n- Module-level documentation\n- Usage examples\n- Error handling documentation\n\nFollow standard documentation conventions for the language.",
            file_request_mode="code_only",  # Return documented code
            description="Add docs with fully documented files",
            tags=["documentation", "docstrings", "comments"],
            model_preference="grok-code-fast-1"
        )
        
        # Refactoring Template
        templates["refactor"] = PromptTemplate(
            name="Refactor Code",
            prompt="Please refactor this codebase to improve structure and maintainability. Focus on:\n\n- Breaking down large functions/classes\n- Improving naming conventions\n- Reducing code duplication\n- Applying design patterns where appropriate\n- Improving modularity\n- Enhancing testability\n\nMaintain the same functionality while improving code quality.",
            file_request_mode="code_todo",  # Return code + migration checklist
            description="Restructure code for better maintainability",
            tags=["refactoring", "structure", "maintainability"],
            model_preference="grok-4-fast-reasoning"
        )
        
        # Testing Template
        templates["testing"] = PromptTemplate(
            name="Add Tests",
            prompt="Please create comprehensive tests for this codebase. Include:\n\n- Unit tests for individual functions/methods\n- Integration tests for component interactions\n- Edge case testing\n- Error condition testing\n- Test data setup and teardown\n- Mock objects where appropriate\n\nUse appropriate testing frameworks and follow testing best practices.",
            file_request_mode="code_only",  # Return test files
            description="Generate comprehensive test suite",
            tags=["testing", "unit-tests", "quality-assurance"],
            model_preference="grok-code-fast-1"
        )
        
        # Code Explanation Template
        templates["explain"] = PromptTemplate(
            name="Explain Code",
            prompt="Please provide a detailed explanation of this codebase. Include:\n\n- Overall architecture and design\n- Key algorithms and data structures used\n- Flow of execution\n- Purpose of each major component\n- Dependencies and interactions\n- Notable design decisions\n\nMake the explanation accessible to both beginners and experienced developers.",
            file_request_mode="standard",  # Just explanation, no code
            description="Detailed code explanation and analysis",
            tags=["explanation", "architecture", "learning"],
            model_preference="grok-4-fast-reasoning"
        )
        
        # Migration Template
        templates["migrate"] = PromptTemplate(
            name="Migrate/Modernize",
            prompt="Please help modernize this codebase. Consider:\n\n- Updating to newer language features\n- Replacing deprecated APIs\n- Improving compatibility\n- Adopting modern patterns\n- Updating dependencies\n- Enhancing type safety\n\nProvide the updated code with migration notes and compatibility considerations.",
            file_request_mode="code_todo",  # Return code + migration steps
            description="Modernize code with updated versions",
            tags=["migration", "modernization", "updates"],
            model_preference="grok-4-fast-reasoning"
        )
        
        # Custom Template (empty)
        templates["custom"] = PromptTemplate(
            name="Custom",
            prompt="",
            file_request_mode="standard",  # Default to standard
            description="Write your own prompt",
            tags=["custom"],
            model_preference="grok-code-fast-1"
        )
        
        return templates
        
    def get_template(self, template_id: str) -> PromptTemplate:
        """Get a template by ID"""
        return self.templates.get(template_id, self.templates["custom"])
        
    def get_all_templates(self) -> Dict[str, PromptTemplate]:
        """Get all available templates"""
        return self.templates.copy()
        
    def get_template_list(self) -> List[tuple]:
        """Get list of templates as (id, name, description) tuples"""
        return [
            (template_id, template.name, template.description)
            for template_id, template in self.templates.items()
        ]
        
    def get_templates_by_tag(self, tag: str) -> Dict[str, PromptTemplate]:
        """Get templates that contain a specific tag"""
        return {
            template_id: template
            for template_id, template in self.templates.items()
            if tag in template.tags
        }
        
    def add_custom_template(self, template_id: str, template: PromptTemplate):
        """Add a custom template"""
        self.templates[template_id] = template
        
    def remove_custom_template(self, template_id: str):
        """Remove a custom template"""
        if template_id in self.templates and template_id not in self._get_builtin_template_ids():
            del self.templates[template_id]
            
    def _get_builtin_template_ids(self) -> set:
        """Get the set of built-in template IDs"""
        return {
            "code_review", "bug_fix", "performance", "security", 
            "documentation", "refactor", "testing", "explain", 
            "migrate", "custom"
        }
        
    def get_recommended_model(self, template_id: str) -> str:
        """Get the recommended model for a template"""
        template = self.get_template(template_id)
        return template.model_preference
        
    def is_file_request_recommended(self, template_id: str) -> bool:
        """Check if file request is recommended for a template"""
        template = self.get_template(template_id)
        return template.request_files


# Global template manager instance
template_manager = TemplateManager()


def get_template_manager() -> TemplateManager:
    """Get the global template manager instance"""
    return template_manager