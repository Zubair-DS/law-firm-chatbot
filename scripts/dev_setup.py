"""
Development environment setup script.
"""

import os
import subprocess
import sys
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False


def setup_development_environment():
    """Set up the development environment."""
    
    print("🚀 Setting up Law Firm Chatbot development environment...")
    
    # Check if we're in a virtual environment
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️ Warning: You're not in a virtual environment!")
        print("It's recommended to create one:")
        print("python -m venv venv")
        print("venv\\Scripts\\activate  # Windows")
        print("source venv/bin/activate  # Linux/Mac")
        
        response = input("\nContinue anyway? (y/N): ")
        if response.lower() != 'y':
            return False
    
    # Install Python dependencies
    if not run_command("pip install -r requirements.txt", "Installing main dependencies"):
        return False
    
    if not run_command("pip install -r requirements-dev.txt", "Installing development dependencies"):
        return False
    
    # Create .env file if it doesn't exist
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        print("📄 Creating .env file from template...")
        env_file.write_text(env_example.read_text())
        print("✅ Created .env file")
        print("⚠️ Please update .env file with your actual Azure credentials")
    elif not env_file.exists():
        print("❌ .env.example file not found")
        return False
    
    # Create logs directory
    logs_dir = Path("logs")
    if not logs_dir.exists():
        logs_dir.mkdir()
        print("✅ Created logs directory")
    
    # Install pre-commit hooks
    if run_command("pre-commit install", "Installing pre-commit hooks"):
        print("✅ Pre-commit hooks installed")
    
    # Run initial code quality checks
    print("\n🔍 Running code quality checks...")
    
    # Format code
    run_command("black app/ --check", "Checking code formatting")
    run_command("isort app/ --check-only", "Checking import sorting")
    
    # Lint code
    run_command("flake8 app/", "Running flake8 linting")
    
    # Type checking
    run_command("mypy app/", "Running type checking")
    
    print("\n🎉 Development environment setup completed!")
    print("\nNext steps:")
    print("1. Update .env file with your Azure credentials")
    print("2. Run: python scripts/setup_azure.py")
    print("3. Start development server: uvicorn app.main:app --reload")
    print("4. Visit: http://localhost:8000/docs")
    
    return True


def main():
    """Main function."""
    if setup_development_environment():
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
