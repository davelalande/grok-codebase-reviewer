# 🤖 Grok Codebase Reviewer

**A professional desktop tool for submitting entire codebases to Grok AI for comprehensive analysis and code generation.**

[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform: Windows | macOS | Linux](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)](https://github.com/davelalande/grok-codebase-reviewer)

---

## ✨ Features

- **📁 Smart File Compilation** - Automatically merge multiple files into a single, well-formatted document
- **💰 Transparent Cost Estimation** - See exact costs before every submission
- **🎯 Template System** - Pre-built prompts for common tasks (code review, bug fixes, refactoring, etc.)
- **📝 Three Response Types**:
  - Standard analysis
  - Code files only (formatted for easy extraction)
  - Code files + implementation checklist
- **🔄 Conversation History** - Full session logging with cost tracking
- **🛡️ Duplicate Detection** - Prevents accidental resubmissions of the same codebase
- **💾 File Extraction** - Automatically save corrected code files from Grok's responses
- **📊 Statistics Tracking** - Monitor token usage, costs, and response times
- **🎨 Modern UI** - Clean, intuitive three-panel interface

---

## 📸 Screenshots

### Adding Files - Folder Selection
![Add Folder](screenshots/add_codebase_folder_and_subs.png)
*Recursive folder scanning with automatic filtering*

### Adding Files - Individual Selection
![Add Files](screenshots/add_files_individually.png)
*Select specific files to include*

### Template Selection
![Templates](screenshots/templates.png)
*9 pre-built templates for common tasks*

### Compile Codebase
![Compile](screenshots/compile_codebase.png)
*Preview merged codebase before submission*

### Model Selection
![Model Selection](screenshots/grok_model_selection.png)
*Choose from three Grok models with different capabilities*

### Cost Confirmation
![Cost Detail](screenshots/submission_costs_detail.png)
*Transparent cost breakdown before every submission*

### Save Extracted Files
![Save Files](screenshots/save_extracted_files.png)
*Easy file extraction with preview and selection*

### Save Confirmation
![Save Confirmation](screenshots/save_file_confirmation.png)
*Timestamp support to prevent overwriting*

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.7+** (3.8+ recommended)
- **Grok API Key** from [xAI](https://x.ai)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/davelalande/grok-codebase-reviewer.git
   cd grok-codebase-reviewer
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python main.py
   ```

### Getting Your Grok API Key

1. Visit [x.ai](https://x.ai) and sign up
2. Navigate to API settings
3. Generate a new API key
4. Copy the key (starts with `xai-`)
5. Paste it into the application's "API Key" field

---

## 📖 How to Use

### Three-Panel Workflow

#### 1️⃣ **File Panel (Left)** - Select Your Code
- Click **"Add Files"** to select individual files
- Click **"Add Folder"** to include entire directories
- The app automatically filters by extension (`.py`, `.js`, `.md`, etc.)
- Excludes junk directories (`__pycache__`, `node_modules`, `.git`)

#### 2️⃣ **Preview Panel (Center)** - Configure Your Request
1. Click **"Compile Codebase"** to merge files into one document
2. Choose a template or write custom instructions
3. Select response type:
   - **⚪ Standard Response** - Get analysis only
   - **📄 Code Files Only** - Get corrected code in extractable format
   - **📋 Code Files + Todo List** - Get code plus step-by-step checklist

#### 3️⃣ **Grok Panel (Right)** - Submit & Save
1. Enter your Grok API key
2. Select a model:
   - `grok-code-fast-1` - Best for coding tasks
   - `grok-4-fast-reasoning` - Deep analysis with reasoning
   - `grok-4-fast-non-reasoning` - Fast general responses
3. Click **"Submit to Grok"**
4. Review cost estimate and confirm
5. Use **"Copy Response"** or **"Save Files"** buttons

---

## 🎯 Use Cases

### Code Review
```
Select Template: "Code Review"
Response Type: Standard Response
Result: Detailed analysis of quality, security, and best practices
```

### Bug Fixing
```
Select Template: "Bug Fix"
Response Type: Code Files Only
Result: Corrected files ready to replace originals
```

### Refactoring
```
Select Template: "Refactor Code"
Response Type: Code Files + Todo List
Result: Improved code + migration checklist
```

### Adding Tests
```
Select Template: "Add Tests"
Response Type: Code Files Only
Result: Complete test suite files
```

---

## ⚙️ Configuration

### Settings Location
- **Windows**: `%USERPROFILE%\.grok_codebase_reviewer\config.json`
- **macOS/Linux**: `~/.grok_codebase_reviewer/config.json`

### Logs Location
Project root: `./logs/`

### Customization

Edit `config.json` to customize:
- Default model
- File extensions to include
- Exclude patterns
- Theme preferences

---

## 💰 Cost Information

### Token Pricing (as of October 2025)

| Model | Input | Output | Reasoning |
|-------|--------|--------|-----------|
| grok-code-fast-1 | $0.20/M | $1.50/M | N/A |
| grok-4-fast-reasoning | $0.20/M | $0.50/M | $0.50/M |
| grok-4-fast-non-reasoning | $0.20/M | $0.50/M | N/A |

**M** = Million tokens

### Typical Costs
- Small codebase (5 files, 1,000 lines): **~$0.001 - $0.01**
- Medium codebase (20 files, 5,000 lines): **~$0.01 - $0.05**
- Large codebase (50+ files, 15,000+ lines): **~$0.05 - $0.20**

💡 **Tip**: Use caching for follow-up questions to save 75% on repeated input!

---

## 🛠️ Development

### Project Structure
```
grok-codebase-reviewer/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
├── logs/                   # Conversation logs
├── app/                    # Application controllers
├── config/                 # Settings & templates
├── core/                   # Business logic
├── ui/                     # User interface
│   ├── file_panel.py
│   ├── preview_panel.py
│   ├── grok_panel.py
│   └── dialogs/
└── utils/                  # Utilities
```

### Dependencies
- `ttkbootstrap>=1.10.1` - Modern UI themes
- `requests>=2.31.0` - HTTP requests
- `chardet>=5.2.0` - Encoding detection

---

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### How to Contribute
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Dave Lalande**

- GitHub: [@davelalande](https://github.com/davelalande)
- X/Twitter: [@davelalande](https://x.com/davelalande)

---

## 🙏 Acknowledgments

- Built with [xAI Grok API](https://x.ai)
- UI powered by [ttkbootstrap](https://ttkbootstrap.readthedocs.io/)
- Inspired by the need for better code review tools

---

## 🐛 Issues & Support

Found a bug? Have a feature request?

- Open an issue on [GitHub Issues](https://github.com/davelalande/grok-codebase-reviewer/issues)
- Check existing issues before creating new ones
- Provide clear reproduction steps for bugs

---

## 🔮 Roadmap

- [ ] Support for custom model configurations
- [ ] Diff viewer for comparing original vs. corrected code
- [ ] Batch processing for multiple codebases
- [ ] Export conversation history to Markdown
- [ ] Integration with version control systems
- [ ] Custom template creation in UI
- [ ] Response quality metrics

---

## ⭐ Star History

If you find this tool useful, please consider giving it a star! ⭐

---

**Made with ❤️ by developers, for developers**