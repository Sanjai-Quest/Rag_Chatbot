"""Quick setup and execution script with time estimates."""
import os
import sys
import subprocess
from pathlib import Path

def print_status(message, status="info"):
    """Print colored status message."""
    colors = {
        "info": "\033[94m",  # Blue
        "success": "\033[92m",  # Green
        "warning": "\033[93m",  # Yellow
        "error": "\033[91m",  # Red
    }
    reset = "\033[0m"
    print(f"{colors.get(status, '')}{message}{reset}")

def check_files():
    """Check if all required files exist."""
    print_status("\n=== Checking Files ===", "info")
    
    required_files = [
        "main.py", "config.py", "security.py", "rag_engine.py",
        "document_processor.py", "cache_manager.py", "queue_manager.py",
        "requirements.txt", "hr-policy.pdf", "it-support.pdf"
    ]
    
    missing = []
    for file in required_files:
        if Path(file).exists():
            print_status(f"✓ {file}", "success")
        else:
            print_status(f"✗ {file}", "error")
            missing.append(file)
    
    if missing:
        print_status(f"\n❌ Missing files: {', '.join(missing)}", "error")
        return False
    
    print_status("\n✅ All required files present!", "success")
    return True

def check_env():
    """Check and create .env file."""
    print_status("\n=== Checking Environment File ===", "info")
    
    if Path(".env").exists():
        print_status("✓ .env file exists", "success")
        return True
    
    print_status("⚠ .env file not found. Creating from template...", "warning")
    
    # Create basic .env with demo values
    env_content = """# OpenAI Configuration (REQUIRED - Add your key)
OPENAI_API_KEY=sk-your-openai-api-key-here
OPENAI_MODEL=gpt-4-turbo-preview

# Security (Generated demo keys - CHANGE IN PRODUCTION)
SECRET_KEY=demo_secret_key_change_in_production_12345678
ENCRYPTION_KEY=demo_encryption_key_change_in_production==
JWT_SECRET_KEY=demo_jwt_secret_change_in_production_12345

# Authentication
ENABLE_2FA=true
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis Cache
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# Vector Database
CHROMA_PERSIST_DIR=./chroma_db
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Performance
MAX_CONCURRENT_USERS=5
RESPONSE_TIMEOUT_SECONDS=5
CACHE_TTL_SECONDS=3600

# RAG Configuration
SIMILARITY_THRESHOLD=0.7
TOP_K_RESULTS=3
MAX_RESPONSE_LENGTH=500

# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/chatbot.log
"""
    
    with open(".env", "w") as f:
        f.write(env_content)
    
    print_status("✓ Created .env file", "success")
    print_status("⚠ IMPORTANT: Add your OpenAI API key to .env file!", "warning")
    return True

def check_dependencies():
    """Check if dependencies need installation."""
    print_status("\n=== Checking Dependencies ===", "info")
    
    try:
        import fastapi
        import uvicorn
        import pypdf
        import chromadb
        import openai
        print_status("✓ Core dependencies installed", "success")
        return True
    except ImportError as e:
        print_status(f"⚠ Missing dependencies: {e}", "warning")
        return False

def create_directories():
    """Create required directories."""
    print_status("\n=== Creating Directories ===", "info")
    
    directories = ["logs", "chroma_db"]
    for dir_name in directories:
        Path(dir_name).mkdir(exist_ok=True)
        print_status(f"✓ {dir_name}/", "success")
    
    return True

def estimate_time():
    """Estimate setup and execution time."""
    print_status("\n=== Time Estimates ===", "info")
    
    estimates = {
        "Installing dependencies": "2-5 minutes (if needed)",
        "Processing PDFs (~46MB)": "3-8 minutes (first time only)",
        "Creating vector database": "2-5 minutes (first time only)",
        "Starting server": "5-10 seconds",
        "Total first-time setup": "10-20 minutes",
        "Subsequent starts": "5-10 seconds (cached)"
    }
    
    for task, time in estimates.items():
        print(f"  • {task}: {time}")
    
    # Check if vector DB already exists
    if Path("chroma_db").exists() and any(Path("chroma_db").iterdir()):
        print_status("\n✓ Vector DB exists - subsequent start will be FAST!", "success")
        return "fast"
    else:
        print_status("\n⚠ First-time setup required - will take 10-20 minutes", "warning")
        return "slow"

def main():
    """Main setup check."""
    print_status("="*60, "info")
    print_status("   Enterprise Chatbot - Setup Checker", "info")
    print_status("="*60, "info")
    
    # Check files
    if not check_files():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Check/create .env
    if not check_env():
        sys.exit(1)
    
    # Check dependencies
    deps_installed = check_dependencies()
    
    # Time estimates
    speed = estimate_time()
    
    # Summary
    print_status("\n" + "="*60, "info")
    print_status("   SETUP SUMMARY", "info")
    print_status("="*60, "info")
    
    if not deps_installed:
        print_status("\n📦 NEXT STEP: Install dependencies", "warning")
        print_status("   Command: pip install -r requirements.txt", "info")
        print_status("   Time: 2-5 minutes\n", "info")
    
    if speed == "slow":
        print_status("📚 NEXT STEP: Initialize vector database", "warning")
        print_status("   Command: python document_processor.py", "info")
        print_status("   Time: 5-10 minutes (one-time setup)\n", "info")
    
    print_status("🚀 FINAL STEP: Start the server", "success")
    print_status("   Command: python main.py", "info")
    print_status("   Time: 5-10 seconds\n", "info")
    
    print_status("🌐 Web Interface: http://localhost:8000/static/index.html", "success")
    
    # Check OpenAI key
    print_status("\n" + "="*60, "warning")
    print_status("⚠️  IMPORTANT: Verify OpenAI API key in .env file!", "warning")
    print_status("="*60 + "\n", "warning")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
