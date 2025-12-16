#!/usr/bin/env python3
"""
Setup script for the No-Code Agent System
"""

import os
import sys
import subprocess
from pathlib import Path


def print_header():
    """Print setup header"""
    print("=" * 60)
    print("No-Code Agent System Setup")
    print("=" * 60)
    print()


def check_python_version():
    """Check if Python version is compatible"""
    print("Checking Python version...")
    
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True


def install_dependencies():
    """Install required dependencies"""
    print("\nInstalling dependencies...")
    
    requirements_file = Path("requirements.txt")
    if not requirements_file.exists():
        print("❌ Error: requirements.txt not found")
        return False
    
    try:
        # Try using uv first, then pip
        try:
            subprocess.run(["uv", "pip", "install", "-r", "requirements.txt"], 
                         check=True, capture_output=True)
            print("✅ Dependencies installed using uv")
        except (subprocess.CalledProcessError, FileNotFoundError):
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                         check=True, capture_output=True)
            print("✅ Dependencies installed using pip")
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False


def create_directories():
    """Create necessary directories"""
    print("\nCreating directories...")
    
    directories = [
        "logs",
        "data",
        "temp",
        "backups",
        "config"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    return True


def setup_configuration():
    """Set up configuration files"""
    print("\nSetting up configuration...")
    
    config_file = Path("config/settings.yaml")
    config_template = Path("config/settings.yaml")
    
    if config_file.exists():
        print("⚠️  Configuration file already exists")
        response = input("Do you want to overwrite it? (y/N): ")
        if response.lower() != 'y':
            print("✅ Keeping existing configuration")
            return True
    
    # Create default configuration
    default_config = """# No-Code Agent System Configuration
api_keys:
  # Codestral API Key - Get from https://codestral.mistral.ai/
  codestral: ""
  
  # GitHub Token (optional)
  github: ""

agents:
  planner:
    type: "task_planner"
    model: "codestral"
    max_iterations: 10
    temperature: 0.7
    
  executor:
    type: "task_executor"
    model: "codestral"
    timeout: 300
    temperature: 0.3
    
  coordinator:
    type: "agent_coordinator"
    max_agents: 5

logging:
  level: "INFO"
  file: "logs/agent.log"

storage:
  data_dir: "data"
  temp_dir: "temp"
  backup_enabled: true
"""
    
    try:
        with open(config_file, 'w') as f:
            f.write(default_config)
        print("✅ Configuration file created: config/settings.yaml")
        print("⚠️  Please add your API keys to config/settings.yaml")
        return True
    except Exception as e:
        print(f"❌ Error creating configuration: {e}")
        return False


def test_installation():
    """Test the installation"""
    print("\nTesting installation...")
    
    # Test basic imports
    try:
        sys.path.append(str(Path.cwd()))
        from config.settings import Settings
        print("✅ Settings module imported successfully")
    except Exception as e:
        print(f"❌ Settings import failed: {e}")
        return False
    
    # Test settings creation
    try:
        settings = Settings("config/settings.yaml")
        print("✅ Settings created successfully")
    except Exception as e:
        print(f"❌ Settings creation failed: {e}")
        return False
    
    return True


def print_next_steps():
    """Print next steps for the user"""
    print("\n" + "=" * 60)
    print("SETUP COMPLETE!")
    print("=" * 60)
    print()
    print("Next steps:")
    print()
    print("1. Add your API keys to config/settings.yaml:")
    print("   - Get your Codestral API key from: https://codestral.mistral.ai/")
    print()
    print("2. Test the system:")
    print("   python examples/basic_usage.py")
    print()
    print("3. Run the CLI interface:")
    print("   python cli.py --help")
    print()
    print("4. Read the documentation:")
    print("   docs/DOCUMENTATION.md")
    print()
    print("5. Run tests:")
    print("   pytest tests/")
    print()


def main():
    """Main setup function"""
    print_header()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Setup failed during dependency installation")
        sys.exit(1)
    
    # Create directories
    if not create_directories():
        print("\n❌ Setup failed during directory creation")
        sys.exit(1)
    
    # Setup configuration
    if not setup_configuration():
        print("\n❌ Setup failed during configuration setup")
        sys.exit(1)
    
    # Test installation
    if not test_installation():
        print("\n❌ Setup failed during installation test")
        sys.exit(1)
    
    # Print next steps
    print_next_steps()


if __name__ == "__main__":
    main()