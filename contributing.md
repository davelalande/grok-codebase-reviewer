# Contributing to Grok Codebase Reviewer

First off, thank you for considering contributing to Grok Codebase Reviewer! 🎉

## 🤝 Code of Conduct

This project follows a simple principle: **Be respectful and professional**. We welcome contributions from everyone, regardless of their level of experience.

## 🐛 Reporting Bugs

Before creating bug reports, please check existing issues to avoid duplicates.

### How to Submit a Good Bug Report

Include the following information:

- **Clear title** - Be specific about the problem
- **Steps to reproduce** - Detailed steps to recreate the issue
- **Expected behavior** - What should happen
- **Actual behavior** - What actually happens
- **Screenshots** - If applicable
- **Environment**:
  - OS (Windows/macOS/Linux)
  - Python version (`python --version`)
  - Application version
- **Logs** - From `./logs/` directory if relevant

**Example:**
```
Title: "Save Files" button remains disabled after code extraction

Environment:
- Windows 11
- Python 3.10.8
- Grok Codebase Reviewer v1.0.0

Steps to reproduce:
1. Compile codebase with 3 .py files
2. Submit with "Code Files Only" response type
3. Grok returns formatted code blocks
4. "Save Files" button stays disabled

Expected: Button should be enabled
Actual: Button remains grayed out
```

## 💡 Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, please include:

- **Clear title** - Describe the feature concisely
- **Detailed description** - Explain why this would be useful
- **Use case** - Provide a real-world example
- **Alternatives** - Mention any workarounds you've tried
- **Mockups** - If applicable, include screenshots or diagrams

## 🔧 Development Setup

### Prerequisites
- Python 3.7+ (3.8+ recommended)
- Git
- Virtual environment tool (venv or conda)

### Setup Steps

1. **Fork and clone**
   ```bash
   git clone https://github.com/YOUR_USERNAME/grok-codebase-reviewer.git
   cd grok-codebase-reviewer
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Activate it:
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

5. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

## 📝 Coding Guidelines

### Python Style
- Follow **PEP 8** style guide
- Use **4 spaces** for indentation (not tabs)
- Maximum line length: **100 characters**
- Use **type hints** where appropriate
- Write **docstrings** for all functions and classes

### Example:
```python
def calculate_tokens(text: str, is_code: bool = False) -> int:
    """
    Calculate estimated token count for given text.
    
    Args:
        text: Input text to tokenize
        is_code: Whether text contains code (affects multiplier)
        
    Returns:
        Estimated token count
    """
    char_count = len(text)
    base_tokens = char_count / 4
    
    if is_code:
        base_tokens *= 1.2
        
    return int(base_tokens)
```

### Code Organization
- Keep functions **focused** - one responsibility per function
- Use **meaningful variable names** - `user_message` not `um`
- Separate **concerns** - UI logic separate from business logic
- Add **comments** for complex logic only
- Avoid **magic numbers** - use named constants

### Project Structure
```
core/          # Business logic (no UI code)
ui/            # User interface components only
config/        # Settings and configuration
utils/         # Utility functions and helpers
app/           # Application controllers and managers
```

## 🧪 Testing

Before submitting a PR:

1. **Manual testing**
   - Test your changes thoroughly
   - Try different file types
   - Test with different models
   - Verify cost calculations

2. **Edge cases**
   - Empty files
   - Very large files (>100KB)
   - Special characters in filenames
   - Network errors
   - API key errors

3. **Cross-platform** (if possible)
   - Test on Windows/macOS/Linux
   - Verify UI renders correctly

## 📤 Pull Request Process

1. **Update documentation**
   - Update README.md if needed
   - Add docstrings to new functions
   - Update CHANGELOG.md

2. **Commit messages**
   - Use clear, descriptive messages
   - Start with a verb (Add, Fix, Update, Remove)
   - Reference issues if applicable
   
   **Examples:**
   ```
   Add duplicate submission detection
   Fix Save Files button not enabling
   Update cost calculation for new models
   Remove deprecated template system
   ```

3. **Create PR**
   - Fill out the PR template
   - Link related issues
   - Describe what changed and why
   - Include screenshots if UI changed

4. **Code review**
   - Address reviewer feedback
   - Keep discussions professional
   - Be open to suggestions

## 🎯 Good First Issues

New to contributing? Look for issues labeled `good first issue`:

- Documentation improvements
- UI tweaks and enhancements
- Adding new templates
- Fixing typos
- Improving error messages

## 📚 Resources

- [Python PEP 8 Style Guide](https://pep8.org/)
- [Grok API Documentation](https://docs.x.ai/)
- [tkinter Documentation](https://docs.python.org/3/library/tkinter.html)
- [ttkbootstrap Documentation](https://ttkbootstrap.readthedocs.io/)

## 🌟 Recognition

All contributors will be recognized in the README.md Contributors section!

## 📬 Questions?

- Open a GitHub issue with the `question` label
- Reach out on X/Twitter: [@davelalande](https://x.com/davelalande)

---

**Thank you for contributing! Every contribution makes this project better.** 🚀