#!/usr/bin/env python3
"""Quick setup and test script for Traffic Bot"""
import sys
import subprocess
from pathlib import Path


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")


def run_command(cmd, description):
    """Run a command and print status"""
    print(f"⏳ {description}...")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✅ {description} completed")
        return True
    else:
        print(f"❌ {description} failed")
        print(f"Error: {result.stderr}")
        return False


def main():
    print_header("Traffic Bot - Quick Setup")
    
    # Check Python version
    if sys.version_info < (3, 10):
        print("❌ Python 3.10+ required")
        print(f"Current version: {sys.version}")
        return 1
    
    print(f"✅ Python version: {sys.version_info.major}.{sys.version_info.minor}")
    
    # Install dependencies
    if not run_command(
        "pip install -r requirements.txt",
        "Installing Python dependencies"
    ):
        return 1
    
    # Install Playwright browsers
    if not run_command(
        "playwright install chromium",
        "Installing Playwright Chrome browser"
    ):
        return 1
    
    # Create config if doesn't exist
    config_file = Path("config.yaml")
    if not config_file.exists():
        print("\n⚙️  Creating config.yaml from template...")
        import shutil
        shutil.copy("config.yaml.example", "config.yaml")
        print("✅ Created config.yaml")
        print("⚠️  IMPORTANT: Edit config.yaml and add your proxy API key!")
    else:
        print("✅ config.yaml already exists")
    
    # Create .env if doesn't exist
    env_file = Path(".env")
    if not env_file.exists():
        print("\n⚙️  Creating .env from template...")
        import shutil
        shutil.copy(".env.example", ".env")
        print("✅ Created .env")
        print("⚠️  IMPORTANT: Edit .env and add your proxy API key!")
    else:
        print("✅ .env already exists")
    
    print_header("Setup Complete!")
    
    print("Next steps:")
    print("1. Edit config.yaml and add your proxy API key")
    print("2. Edit data/keywords.csv with your keywords")
    print("3. Run the bot: python src/main.py --max 1")
    print("\n")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
