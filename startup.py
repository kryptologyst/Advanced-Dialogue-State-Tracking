#!/usr/bin/env python3
"""
Startup script for Advanced Dialogue State Tracking
Provides easy commands to run different components of the system.
"""

import sys
import subprocess
import os
from pathlib import Path

def run_core_demo():
    """Run the core dialogue tracker demo."""
    print("🚀 Running Core Dialogue State Tracking Demo...")
    subprocess.run([sys.executable, "dialogue_tracker.py"])

def run_mock_database_demo():
    """Run the mock database demo."""
    print("🗄️ Running Mock Database Demo...")
    subprocess.run([sys.executable, "mock_database.py"])

def run_tests():
    """Run the test suite."""
    print("🧪 Running Test Suite...")
    subprocess.run([sys.executable, "-m", "pytest", "test_dialogue_tracker.py", "-v"])

def run_web_app():
    """Run the FastAPI web application."""
    print("🌐 Starting Web Application...")
    print("📱 Open your browser to: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/api/docs")
    subprocess.run([sys.executable, "app.py"])

def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing Dependencies...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def show_help():
    """Show help information."""
    print("""
🚀 Advanced Dialogue State Tracking - Startup Script

Usage: python startup.py [command]

Commands:
  core        Run core dialogue tracker demo
  database    Run mock database demo  
  tests       Run test suite
  web         Start web application
  install     Install dependencies
  help        Show this help message

Examples:
  python startup.py core      # Run core demo
  python startup.py web        # Start web app
  python startup.py tests     # Run tests
""")

def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        show_help()
        return
    
    command = sys.argv[1].lower()
    
    if command == "core":
        run_core_demo()
    elif command == "database":
        run_mock_database_demo()
    elif command == "tests":
        run_tests()
    elif command == "web":
        run_web_app()
    elif command == "install":
        install_dependencies()
    elif command == "help":
        show_help()
    else:
        print(f"❌ Unknown command: {command}")
        show_help()

if __name__ == "__main__":
    main()
