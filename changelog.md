# Changelog

All notable changes to Grok Codebase Reviewer will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-10-01

### 🎉 Initial Release

The first stable release of Grok Codebase Reviewer!

### ✨ Added

#### Core Features
- **Three-panel interface** for streamlined workflow
- **Smart file compilation** with automatic filtering
- **Template system** with 9 pre-built prompts:
  - Code Review
  - Bug Fix
  - Performance Optimization
  - Security Analysis
  - Add Documentation
  - Refactor Code
  - Add Tests
  - Explain Code
  - Migrate/Modernize

#### Response Types
- **Standard Response** - Analysis and recommendations
- **Code Files Only** - Formatted code blocks for easy extraction
- **Code Files + Todo List** - Code plus implementation checklist

#### API Integration
- **Full Grok API support** with three models:
  - grok-code-fast-1 (optimized for coding)
  - grok-4-fast-reasoning (deep analysis)
  - grok-4-fast-non-reasoning (fast responses)
- **Transparent cost estimation** before every submission
- **Token usage tracking** with detailed breakdowns
- **Prompt caching support** for 75% cost savings on follow-ups

#### File Management
- **Recursive directory scanning** with smart filtering
- **Multiple file format support** (.py, .js, .md, .json, etc.)
- **Automatic exclusion** of junk directories
- **Character encoding detection** with fallback
- **File statistics display** (count, size, extensions)

#### Code Extraction
- **Automatic code block detection** from responses
- **Multiple format support**:
  - Python-style comments (# filename.py)
  - JavaScript-style comments (// filename.js)
  - Markdown headers
  - Filename prefixes
- **Timestamp support** for saved filenames
- **Batch file saving** with directory creation
- **Preview before saving** functionality

#### User Experience
- **Welcome dialog** with interactive tutorial
- **Duplicate submission detection** to prevent waste
- **Conversation history** with full logging
- **Session statistics** (tokens, costs, response times)
- **Copy to clipboard** for responses and codebases
- **Export compiled codebases** to text files
- **Modern dark theme** via ttkbootstrap

#### Settings & Configuration
- **Persistent API key storage**
- **Customizable file extensions**
- **Configurable exclude patterns**
- **Last directory memory**
- **Window geometry preservation**
- **Template preferences**
- **Max log files setting**

#### Logging
- **Session-based logging** in JSONL format
- **Cost tracking** across sessions
- **Error logging** with full tracebacks
- **Conversation export** to Markdown/JSON
- **Automatic log cleanup** (configurable)

#### Dialogs
- **Cost confirmation dialog** with detailed breakdowns
- **File save dialog** with preview and selection
- **About dialog** with links and credits
- **Welcome guide** for first-time users

### 🎨 UI Components

- **File Panel** - Intuitive file selection and management
- **Preview Panel** - Message composition and codebase preview
- **Grok Panel** - API configuration and response display
- **Status Bar** - Real-time statistics and API status
- **Menu Bar** - File operations, view options, help

### 🔧 Technical

- **Async submission** for non-blocking UI
- **Thread-safe operations** for background tasks
- **Progress callbacks** for long operations
- **Cancellation support** for submissions
- **Error recovery** with user-friendly messages
- **Cross-platform support** (Windows, macOS, Linux)

### 📝 Documentation

- Comprehensive README with examples
- Contributing guidelines
- License (MIT)
- Code of conduct
- Inline documentation with docstrings
- Type hints throughout codebase

---

## [Unreleased]

### 🔮 Planned Features

- Diff viewer for comparing original vs. corrected code
- Custom template creation in UI
- Batch processing for multiple codebases
- Integration with version control (git)
- Response quality metrics
- Custom model configurations
- Dark/light theme toggle
- Keyboard shortcuts customization

---

## Version History

- **1.0.0** (2025-10-01) - Initial release

---

## Upgrading

### From 0.x to 1.0.0
This is the first stable release. No upgrade path needed.

---

## Support

For issues, feature requests, or questions:
- GitHub Issues: https://github.com/davelalande/grok-codebase-reviewer/issues
- X/Twitter: [@davelalande](https://x.com/davelalande)

---

*Keep a changelog, stay organized, build better software.* 📝