#!/usr/bin/env python3
"""
Test program for Grok Codebase Review
Tests codebase compilation + submission to all three Grok models
"""

import requests
import json
import os
import sys
from pathlib import Path
from typing import Dict, Any, List
import time

class CodebaseGrokTester:
    def __init__(self, api_key: str = None):
        """Initialize with API key"""
        self.api_key = api_key or os.getenv('GROK_API_KEY')
        if not self.api_key:
            raise ValueError("API key required. Set GROK_API_KEY environment variable or pass as parameter")
        
        # xAI API endpoint
        self.base_url = "https://api.x.ai/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Available models
        self.models = [
            "grok-code-fast-1",           # New coding model
            "grok-4-fast-reasoning",      # Reasoning model  
            "grok-4-fast-non-reasoning"   # Fast model
        ]
    
    def test_connection(self) -> bool:
        """Test API connection"""
        try:
            response = requests.get(f"{self.base_url}/models", headers=self.headers, timeout=10)
            if response.status_code == 200:
                print("✅ Successfully connected to xAI API")
                models = response.json()
                available_models = [model['id'] for model in models.get('data', [])]
                print(f"✅ Available models: {available_models}")
                return True
            else:
                print(f"❌ Connection failed: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def compile_codebase(self, directory: str, extensions: List[str] = None) -> str:
        """Compile codebase from directory"""
        if extensions is None:
            extensions = ['.py', '.txt', '.md', '.json', '.yaml', '.yml']
        
        directory = Path(directory)
        if not directory.exists():
            raise ValueError(f"Directory not found: {directory}")
        
        compiled_parts = []
        file_count = 0
        total_chars = 0
        
        print(f"📁 Scanning directory: {directory}")
        
        # Find all relevant files
        for file_path in directory.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in extensions:
                # Skip common junk directories
                if any(skip in str(file_path) for skip in ['.git', '__pycache__', '.pyc', 'node_modules']):
                    continue
                
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                        content = f.read()
                    
                    # Get relative path
                    relative_path = file_path.relative_to(directory)
                    char_count = len(content)
                    total_chars += char_count
                    file_count += 1
                    
                    # Create file section
                    header = f"# {relative_path}"
                    footer = f"# End of {relative_path} ({char_count:,} characters)"
                    separator = "=" * 80
                    
                    file_section = f"{header}\n\n{content}\n\n{footer}\n\n{separator}\n\n"
                    compiled_parts.append(file_section)
                    
                    print(f"  📄 {relative_path} ({char_count:,} chars)")
                    
                except Exception as e:
                    print(f"  ⚠️  Error reading {file_path}: {e}")
        
        compiled_codebase = "".join(compiled_parts).strip()
        
        print(f"✅ Compiled {file_count} files, {total_chars:,} total characters")
        return compiled_codebase
    
    def send_codebase_request(self, codebase: str, user_message: str, model: str) -> Dict[Any, Any]:
        """Send codebase + message to Grok"""
        
        # Build conversation with codebase as context
        messages = [
            {
                "role": "system",
                "content": f"You are a code review assistant. Here is the codebase to analyze:\n\n{codebase}"
            },
            {
                "role": "user", 
                "content": user_message
            }
        ]
        
        payload = {
            "messages": messages,
            "model": model,
            "stream": False,
            "temperature": 0.7
        }
        
        print(f"🚀 Sending request to {model}...")
        print(f"   📊 Estimated tokens: ~{(len(codebase) + len(user_message)) // 4:,}")
        
        try:
            start_time = time.time()
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=120  # 2 minute timeout for large codebases
            )
            
            response_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                result['response_time'] = response_time
                return result
            else:
                return {
                    "error": f"API Error: {response.status_code}",
                    "details": response.text,
                    "response_time": response_time
                }
        except Exception as e:
            return {"error": f"Request failed: {e}"}
    
    def test_all_models(self, codebase: str, user_message: str):
        """Test codebase review with all available models"""
        
        print(f"\n🧪 Testing codebase review with all models")
        print("=" * 60)
        
        results = {}
        
        for model in self.models:
            print(f"\n🔹 Testing {model}")
            print("-" * 40)
            
            result = self.send_codebase_request(codebase, user_message, model)
            
            if "error" in result:
                print(f"❌ Error: {result['error']}")
                if "details" in result:
                    print(f"   Details: {result['details'][:200]}...")
                results[model] = {"success": False, "error": result["error"]}
                continue
            
            # Parse successful response
            response_data = result.get('choices', [{}])[0].get('message', {})
            response_text = response_data.get('content', 'No response')
            reasoning_content = response_data.get('reasoning_content', '')
            
            # Get usage stats
            usage = result.get('usage', {})
            response_time = result.get('response_time', 0)
            
            if usage:
                reasoning_tokens = usage.get('reasoning_tokens', 0)
                completion_tokens = usage.get('completion_tokens', 0)
                prompt_tokens = usage.get('prompt_tokens', 0)
                total_tokens = usage.get('total_tokens', 0)
                
                # Calculate costs (approximate)
                if model == "grok-code-fast-1":
                    input_cost = (prompt_tokens / 1_000_000) * 0.20
                    output_cost = (completion_tokens / 1_000_000) * 1.50  # Higher for coding model
                else:
                    input_cost = (prompt_tokens / 1_000_000) * 0.20
                    output_cost = (completion_tokens / 1_000_000) * 0.50
                    
                reasoning_cost = (reasoning_tokens / 1_000_000) * 0.50 if reasoning_tokens > 0 else 0
                total_cost = input_cost + output_cost + reasoning_cost
                
                print(f"✅ Response received ({response_time:.1f}s)")
                print(f"📊 Tokens: {total_tokens:,} (P:{prompt_tokens:,}, C:{completion_tokens:,}, R:{reasoning_tokens:,})")
                print(f"💰 Cost: ${total_cost:.6f}")
                
                # Show reasoning if available
                if reasoning_content:
                    print(f"\n🧠 Reasoning Process:")
                    print(f"{reasoning_content[:300]}..." if len(reasoning_content) > 300 else reasoning_content)
                
                # Show response preview
                print(f"\n💬 Response Preview:")
                print(f"{response_text[:500]}..." if len(response_text) > 500 else response_text)
                
                results[model] = {
                    "success": True,
                    "response": response_text,
                    "reasoning": reasoning_content,
                    "tokens": total_tokens,
                    "cost": total_cost,
                    "response_time": response_time
                }
            else:
                print(f"⚠️  No usage data returned")
                results[model] = {"success": True, "response": response_text, "tokens": 0, "cost": 0}
        
        return results
    
    def interactive_codebase_review(self, codebase_dir: str):
        """Interactive codebase review session"""
        
        print(f"\n🔄 Interactive Codebase Review")
        print("=" * 50)
        
        # Compile codebase
        try:
            codebase = self.compile_codebase(codebase_dir)
        except Exception as e:
            print(f"❌ Failed to compile codebase: {e}")
            return
        
        if len(codebase) > 500000:  # ~500k chars
            print(f"⚠️  Large codebase ({len(codebase):,} chars). This will be expensive!")
            confirm = input("Continue? (y/N): ").strip().lower()
            if confirm != 'y':
                return
        
        print("\nSelect model:")
        for i, model in enumerate(self.models, 1):
            print(f"{i}. {model}")
        
        try:
            choice = int(input("\nEnter choice (1-3): ").strip())
            selected_model = self.models[choice - 1]
        except (ValueError, IndexError):
            print("Invalid choice, using grok-code-fast-1")
            selected_model = "grok-code-fast-1"
        
        print(f"\n🤖 Starting interactive session with {selected_model}")
        print("Type your questions about the codebase. Type 'quit' to exit.")
        
        conversation_context = [
            {
                "role": "system",
                "content": f"You are a code review assistant. Here is the codebase to analyze:\n\n{codebase}"
            }
        ]
        
        while True:
            try:
                user_input = input(f"\nYou: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("Goodbye! 👋")
                    break
                
                if not user_input:
                    continue
                
                # Add user message to conversation
                messages = conversation_context + [{"role": "user", "content": user_input}]
                
                payload = {
                    "messages": messages,
                    "model": selected_model,
                    "stream": False,
                    "temperature": 0.7
                }
                
                print("🔄 Processing...")
                
                response = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=self.headers,
                    json=payload,
                    timeout=120
                )
                
                if response.status_code == 200:
                    result = response.json()
                    response_data = result.get('choices', [{}])[0].get('message', {})
                    response_text = response_data.get('content', 'No response')
                    reasoning_content = response_data.get('reasoning_content', '')
                    
                    if reasoning_content and "reasoning" in selected_model:
                        print(f"\n🧠 Reasoning: {reasoning_content[:200]}...")
                    
                    print(f"\nGrok: {response_text}")
                    
                    # Show usage
                    usage = result.get('usage', {})
                    if usage:
                        total_tokens = usage.get('total_tokens', 0)
                        cost_estimate = (total_tokens / 1_000_000) * 0.20
                        print(f"\n📊 Tokens: {total_tokens:,} | Cost: ${cost_estimate:.6f}")
                    
                    # Add to conversation context for follow-ups (this enables caching!)
                    conversation_context.append({"role": "user", "content": user_input})
                    conversation_context.append({"role": "assistant", "content": response_text})
                    
                else:
                    print(f"❌ Error: {response.status_code} - {response.text[:200]}")
                
            except KeyboardInterrupt:
                print("\n\nExiting...")
                break
            except Exception as e:
                print(f"❌ Error: {e}")


def main():
    """Main function"""
    print("🚀 Grok Codebase Review Tester")
    print("=" * 40)
    
    # Check for API key
    api_key = os.getenv('GROK_API_KEY')
    if not api_key:
        print("❌ GROK_API_KEY environment variable not set!")
        print("\nTo set it:")
        print("  export GROK_API_KEY='your_api_key_here'")
        print("  # or on Windows:")
        print("  set GROK_API_KEY=your_api_key_here")
        sys.exit(1)
    
    try:
        # Initialize tester
        tester = CodebaseGrokTester(api_key)
        
        # Test connection
        if not tester.test_connection():
            print("❌ Failed to connect to xAI API")
            sys.exit(1)
        
        print("\nChoose test type:")
        print("1. Quick model comparison test")
        print("2. Interactive codebase review")
        print("3. Test current directory")
        
        choice = input("\nEnter choice (1-3): ").strip()
        
        if choice == "1":
            # Quick test with sample code
            sample_code = '''
def calculate_factorial(n):
    if n < 0:
        return "Error: negative number"
    elif n == 0:
        return 1
    else:
        result = 1
        for i in range(1, n + 1):
            result *= i
        return result

print(calculate_factorial(5))
'''
            user_message = "Please review this code for bugs and improvements."
            
            print("\n🧪 Testing with sample factorial function...")
            results = tester.test_all_models(sample_code, user_message)
            
            print(f"\n📋 Summary:")
            for model, result in results.items():
                if result.get("success"):
                    cost = result.get("cost", 0)
                    tokens = result.get("tokens", 0)
                    time_taken = result.get("response_time", 0)
                    print(f"  {model}: ✅ ${cost:.6f} ({tokens:,} tokens, {time_taken:.1f}s)")
                else:
                    print(f"  {model}: ❌ {result.get('error', 'Unknown error')}")
        
        elif choice == "2":
            codebase_dir = input("Enter codebase directory path: ").strip()
            if not codebase_dir:
                codebase_dir = "."
            tester.interactive_codebase_review(codebase_dir)
        
        elif choice == "3":
            current_dir = "."
            print(f"\n📂 Testing with current directory: {os.path.abspath(current_dir)}")
            tester.interactive_codebase_review(current_dir)
        
        else:
            print("Invalid choice")
    
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()