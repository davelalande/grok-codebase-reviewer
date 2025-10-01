# 🚀 Getting Started with Grok Codebase Reviewer

Welcome! This guide will help you go from zero to reviewing codebases with Grok AI in minutes.

## 📋 Table of Contents

1. [Installation](#installation)
2. [Getting Your API Key](#getting-your-api-key)
3. [First Submission](#first-submission)
4. [Understanding Costs](#understanding-costs)
5. [Response Types Explained](#response-types-explained)
6. [Best Practices](#best-practices)
7. [Troubleshooting](#troubleshooting)
8. [FAQs](#faqs)

---

## 🔧 Installation

### Step 1: Check Python Version

Open a terminal/command prompt and verify Python is installed:

```bash
python --version
# or
python3 --version
```

You need **Python 3.7 or higher** (3.8+ recommended).

**Don't have Python?** Download it from [python.org](https://www.python.org/downloads/)

### Step 2: Download the Application

```bash
git clone https://github.com/davelalande/grok-codebase-reviewer.git
cd grok-codebase-reviewer
```

**No git?** Download the ZIP from GitHub and extract it.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** On some systems, use `pip3` instead of `pip`.

### Step 4: Run the Application

```bash
python main.py
```

**Success!** The application window should open.

---

## 🔑 Getting Your API Key

### Creating an xAI Account

1. **Visit [x.ai](https://x.ai)**
2. Click **"Sign In"** or **"Get Started"**
3. Create an account or sign in with X/Twitter
4. Navigate to **API settings**
5. Click **"Create API Key"**
6. **Copy the key** - it starts with `xai-`
7. **Save it somewhere safe** - you can't see it again!

### Adding Your Key to the Application

1. Open Grok Codebase Reviewer
2. Look at the **right panel** (Grok Configuration)
3. Find the **"API Key"** field
4. Paste your key
5. Click the **"Show"** checkbox to verify it looks correct
6. The status should change to **"API key configured ✓"** in green

**Security Note:** Your API key is stored locally on your computer and never shared.

---

## 🎯 First Submission

Let's walk through your first codebase review step-by-step!

### Example: Review a Simple Python Project

#### Step 1: Select Files (Left Panel)

1. Click **"📂 Add Folder"**
2. Navigate to a small Python project (or use the app's own `core/` folder!)
3. Click **"Select Folder"**

**Result:** You should see files listed in the left panel with their sizes.

#### Step 2: Compile Codebase (Center Panel)

1. Click **"⚙️ Compile Codebase"** button
2. Watch the preview area fill with your merged code
3. Notice the statistics: `Preview: X lines, Y characters`

**What just happened?** All your files were merged into one document with headers and separators.

#### Step 3: Choose a Template (Center Panel)

1. Click the **Template** dropdown
2. Select **"Code Review - General code review and suggestions"**
3. The message area will fill with the template prompt
4. Keep **"⚪ Standard Response"** radio button selected

**What's this?** Templates are pre-written prompts for common tasks. You can also write custom prompts!

#### Step 4: Submit to Grok (Right Panel)

1. Make sure your API key is entered
2. Select model: **"grok-code-fast-1"** (best for code)
3. Click **"🚀 Submit to Grok"**

**Cost Dialog Appears!** This shows you:
- Estimated input tokens
- Estimated output tokens
- **Total cost** (usually $0.001 - $0.05 for small projects)

4. Review the cost
5. Click **"🚀 Submit to Grok"** to confirm

#### Step 5: View the Response

1. Watch the progress: "Sending request..." → "Processing..."
2. Response appears in the conversation area
3. You'll see:
   - Timestamp
   - Grok's analysis
   - Token usage
   - Actual cost

**Done!** You just completed your first codebase review.

---

## 💰 Understanding Costs

### Token Basics

**What's a token?** Roughly 1 token = 4 characters or 3/4 of a word.

- `"Hello world"` = ~3 tokens
- 1,000 characters = ~250 tokens
- 1,000 lines of code = ~5,000-10,000 tokens

### Current Pricing (October 2025)

| Model | Input | Output | Best For |
|-------|--------|--------|----------|
| grok-code-fast-1 | $0.20/M | $1.50/M | Coding tasks |
| grok-4-fast-reasoning | $0.20/M | $0.50/M | Deep analysis |
| grok-4-fast-non-reasoning | $0.20/M | $0.50/M | Quick answers |

**M** = Million tokens

### Real-World Examples

**Small Project (5 files, 1,000 lines)**
- Input: ~5,000 tokens
- Output: ~1,500 tokens
- Cost: **$0.001 - $0.005** (less than a penny!)

**Medium Project (20 files, 5,000 lines)**
- Input: ~25,000 tokens
- Output: ~7,500 tokens
- Cost: **$0.01 - $0.03**

**Large Project (50 files, 15,000 lines)**
- Input: ~75,000 tokens
- Output: ~22,500 tokens
- Cost: **$0.05 - $0.15**

### Cost-Saving Tips

1. **Use prompt caching** - Follow-up questions cost 75% less!
2. **Filter files** - Only include relevant code
3. **Choose the right model** - `grok-code-fast-1` for code, others for analysis
4. **Avoid duplicates** - The app warns you about resubmissions

---

## 📝 Response Types Explained

The three radio buttons in the Preview Panel control what Grok returns:

### ⚪ Standard Response

**Best for:** Analysis, explanations, recommendations

**What you get:**
- Detailed review of your code
- Suggestions for improvements
- Security concerns
- Performance tips
- Best practices advice

**Example use case:**
> "Review this authentication system for security issues"

### 📄 Code Files Only

**Best for:** Getting corrected/improved code

**What you get:**
- Complete, working code files
- Properly formatted in code blocks
- Ready to copy and use
- No extra explanation (just code!)

**How it works:**
- Grok wraps each file in markdown code blocks
- Format: ` ```python\n# filename.py\n[code]\n``` `
- Click "Save Files" to extract them

**Example use case:**
> "Fix all bugs in this database module and return the corrected code"

### 📋 Code Files + Todo List

**Best for:** Complex refactoring or multi-step changes

**What you get:**
- All the code files (like "Code Files Only")
- **PLUS** a detailed implementation checklist
- Step-by-step manual tasks
- Configuration changes needed
- Testing recommendations

**Example output:**
```
[Code files here...]

**Implementation Checklist:**
- [ ] Update database connection string in .env
- [ ] Run migration: python manage.py migrate
- [ ] Update all API consumers to use new endpoint
- [ ] Add new environment variables to production
- [ ] Update documentation in README
```

**Example use case:**
> "Refactor this monolithic app into microservices"

---

## ✅ Best Practices

### File Selection

**✓ Do:**
- Include source code files (.py, .js, .ts, etc.)
- Include configuration files if relevant
- Include README for context

**✗ Don't:**
- Include binary files
- Include node_modules or __pycache__
- Include .git directories
- Submit unrelated files

### Writing Prompts

**✓ Do:**
- Be specific about what you want
- Mention particular concerns
- Ask for explanations of complex parts
- Request examples if needed

**✗ Don't:**
- Be too vague ("make it better")
- Ask multiple unrelated questions
- Include sensitive data (passwords, keys)

### Managing Costs

**✓ Do:**
- Review cost estimates before submitting
- Use templates for consistency
- Ask follow-up questions to benefit from caching
- Keep conversation context for related questions

**✗ Don't:**
- Submit the exact same codebase twice
- Include unnecessary files to inflate token count
- Use expensive models for simple tasks

### Code Extraction

**✓ Do:**
- Review extracted files before saving
- Use timestamp option to prevent overwriting
- Create backups of original files first
- Preview files before replacing originals

**✗ Don't:**
- Blindly save files without reviewing
- Overwrite without backups
- Assume all extracted code is perfect

---

## 🐛 Troubleshooting

### "No API key set" or "API key too short"

**Solution:**
1. Get a valid API key from [x.ai](https://x.ai)
2. Make sure you copied the entire key (starts with `xai-`)
3. Paste into the API Key field
4. Check the status indicator turns green

### "Save Files" button stays disabled

**Problem:** Code wasn't extracted from the response.

**Solutions:**
1. Use **"📄 Code Files Only"** response type
2. Ensure your prompt asks for formatted code
3. Check that Grok's response contains code blocks like:
   ```
   ```python
   # filename.py
   [code here]
   ```
   ```

### High costs / Unexpected charges

**Check:**
1. Review the cost estimate dialog **before** clicking Submit
2. Make sure you're not including huge files (>100KB each)
3. Consider using a cheaper model for analysis
4. Filter unnecessary files

### Application won't start

**Try:**
1. Verify Python version: `python --version` (need 3.7+)
2. Reinstall dependencies: `pip install -r requirements.txt`
3. Check for error messages in terminal
4. Try running from terminal: `python main.py`

### Files not appearing in File Panel

**Check:**
1. File extensions - only certain types are included by default
2. Edit `config.json` to add custom extensions
3. Make sure files aren't in excluded directories (__pycache__, .git, etc.)

---

## ❓ FAQs

### Q: How do I add support for more file types?

**A:** Edit the settings:
1. Find `config.json` in `~/.grok_codebase_reviewer/`
2. Add extensions to `file_extensions` list
3. Example: `".go", ".rs", ".swift"`
4. Restart the application

### Q: Can I use this with other LLMs (ChatGPT, Claude)?

**A:** Not directly, but you can:
1. Compile your codebase
2. Click "📋 Copy to Clipboard"
3. Paste into any other LLM interface

### Q: Does this work offline?

**A:** No, it requires an internet connection to communicate with the Grok API.

### Q: Where are my logs stored?

**A:** In the `./logs/` folder in the project directory. You can access them via:
- Menu: File → Open Logs Directory
- Or directly browse to `./logs/`

### Q: Can I customize the templates?

**A:** Currently, templates are built-in. Custom template UI is planned for v1.1. For now, you can:
1. Select "Custom" template
2. Write your own prompt
3. Or edit `config/templates.py` directly

### Q: How do I update to a new version?

**A:** 
```bash
cd grok-codebase-reviewer
git pull origin main
pip install -r requirements.txt --upgrade
python main.py
```

### Q: Is my code sent anywhere besides Grok?

**A:** No. Your code is sent **only** to the Grok API (xAI servers). It's never stored on any other servers or shared with third parties.

### Q: Can I batch process multiple projects?

**A:** Not yet, but it's planned for v1.1. Currently, you need to:
1. Process one project
2. Clear conversation
3. Process next project

### Q: What happens if I interrupt a submission?

**A:** The request is cancelled immediately. You won't be charged for incomplete requests.

---

## 🆘 Still Need Help?

### Community Support

- **GitHub Issues**: [Open an issue](https://github.com/davelalande/grok-codebase-reviewer/issues)
- **X/Twitter**: [@davelalande](https://x.com/davelalande)

### Before Asking for Help

Please include:
1. Operating system and version
2. Python version
3. Full error message (if any)
4. Steps to reproduce the problem
5. What you expected vs. what happened

---

## 🎓 Next Steps

Now that you're set up:

1. **Try different templates** - Explore all 9 built-in templates
2. **Test response types** - See how "Code Files Only" works
3. **Use follow-ups** - Ask clarifying questions to benefit from caching
4. **Read the [Contributing Guide](CONTRIBUTING.md)** - Help make this better!
5. **Star the repo** ⭐ - Show your support!

---

**Happy coding with Grok AI! 🚀**