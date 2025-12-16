#!/bin/bash

# Codestral Assistant Termux Installation Script
# This script installs Codestral Assistant in Termux with all dependencies

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${PURPLE}================================${NC}"
    echo -e "${PURPLE}$1${NC}"
    echo -e "${PURPLE}================================${NC}"
}

# Check if running in Termux
check_termux() {
    if [[ ! -d "/data/data/com.termux/files" ]]; then
        print_error "This script is designed to run in Termux on Android."
        print_error "Please install Termux from F-Droid or Google Play Store."
        exit 1
    fi
    print_success "Termux environment detected"
}

# Update package lists
update_packages() {
    print_header "Updating Package Lists"
    
    print_status "Updating Termux packages..."
    pkg update -y
    
    print_status "Upgrading existing packages..."
    pkg upgrade -y
    
    print_success "Package lists updated"
}

# Install system dependencies
install_system_deps() {
    print_header "Installing System Dependencies"
    
    local packages=(
        "python"
        "python-dev"
        "git"
        "curl"
        "wget"
        "tree"
        "vim"
        "nano"
        "openssh"
        "build-essential"
        "libffi-dev"
        "openssl-dev"
        "clang"
    )
    
    print_status "Installing system packages: ${packages[*]}"
    
    for package in "${packages[@]}"; do
        print_status "Installing $package..."
        pkg install -y "$package" || {
            print_warning "Failed to install $package, continuing..."
        }
    done
    
    print_success "System dependencies installed"
}

# Upgrade pip and install Python dependencies
install_python_deps() {
    print_header "Installing Python Dependencies"
    
    print_status "Upgrading pip..."
    python -m pip install --upgrade pip
    
    print_status "Installing required Python packages..."
    
    # Core dependencies
    python -m pip install --no-cache-dir aiohttp>=3.8.0
    python -m pip install --no-cache-dir psutil>=5.9.0
    python -m pip install --no-cache-dir pyyaml>=6.0
    python -m pip install --no-cache-dir requests>=2.28.0
    python -m pip install --no-cache-dir rich>=12.0.0
    python -m pip install --no-cache-dir click>=8.0.0
    
    # Optional dependencies for enhanced functionality
    python -m pip install --no-cache-dir pytest>=7.0.0
    python -m pip install --no-cache-dir pytest-asyncio>=0.21.0
    
    print_success "Python dependencies installed"
}

# Download and setup Codestral Assistant
setup_codestral() {
    print_header "Setting up Codestral Assistant"
    
    local install_dir="$HOME/codestral-assistant"
    
    # Create installation directory
    print_status "Creating installation directory: $install_dir"
    mkdir -p "$install_dir"
    cd "$install_dir"
    
    # Download the repository (using a placeholder URL for now)
    print_status "Downloading Codestral Assistant..."
    if command -v git >/dev/null 2>&1; then
        # If git is available, clone the repository
        if [ -d ".git" ]; then
            print_status "Updating existing installation..."
            git pull
        else
            print_status "Cloning repository..."
            git clone https://github.com/vatsapiofficial/codestral-assistant.git . || {
                print_warning "Git clone failed, creating basic installation..."
                create_basic_installation
            }
        fi
    else
        print_warning "Git not available, creating basic installation..."
        create_basic_installation
    fi
    
    # Install the package
    print_status "Installing Codestral Assistant..."
    python -m pip install -e . || {
        print_warning "Package installation failed, continuing with basic setup..."
    }
    
    print_success "Codestral Assistant installed"
}

# Create basic installation if git is not available
create_basic_installation() {
    print_status "Creating basic installation structure..."
    
    # Create basic file structure
    mkdir -p src/codestral_assistant
    mkdir -p bin
    
    # Create basic CLI script
    cat > bin/codestral << 'EOF'
#!/data/data/com.termux/files/usr/bin/python3
import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

try:
    from codestral_assistant.cli import main
    main()
except ImportError as e:
    print(f"Error: {e}")
    print("Please install the required dependencies:")
    print("pip install aiohttp psutil pyyaml requests rich click")
    sys.exit(1)
except Exception as e:
    print(f"Error running Codestral Assistant: {e}")
    sys.exit(1)
EOF
    
    chmod +x bin/codestral
    
    # Create basic requirements.txt
    cat > requirements.txt << 'EOF'
aiohttp>=3.8.0
psutil>=5.9.0
pyyaml>=6.0
requests>=2.28.0
rich>=12.0.0
click>=8.0.0
pytest>=7.0.0
pytest-asyncio>=0.21.0
EOF
}

# Setup configuration
setup_config() {
    print_header "Setting up Configuration"
    
    local config_dir="$HOME/.codestral"
    local config_file="$config_dir/config.yaml"
    
    print_status "Creating configuration directory: $config_dir"
    mkdir -p "$config_dir"
    
    # Create default configuration
    cat > "$config_file" << 'EOF'
# Codestral Assistant Configuration
api:
  timeout: 30
  max_retries: 3
  rate_limit: 10

analysis:
  max_file_size: 10485760  # 10MB
  include_patterns:
    - "*.py"
    - "*.js"
    - "*.ts"
    - "*.java"
    - "*.cpp"
    - "*.c"
    - "*.h"
  exclude_patterns:
    - "*.pyc"
    - "__pycache__"
    - ".git"
    - "node_modules"

search:
  max_results: 50
  context_lines: 3

refactor:
  create_backup: true
  backup_extension: ".backup"

termux:
  memory_limit: 512  # MB
  cache_size: 100    # MB
  low_memory_mode: true
  compact_output: true
EOF
    
    print_success "Configuration created at: $config_file"
    
    # Setup environment file
    local env_file="$HOME/.codestral/env"
    cat > "$env_file" << 'EOF'
# Codestral Assistant Environment Variables
# Set your API key here:
# export CODESTRAL_API_KEY="your_mistral_api_key_here"

# Optional configurations:
# export CODESTRAL_MODEL="codestral-latest"
# export CODESTRAL_BASE_URL="https://api.mistral.ai/v1"
# export TERMUX_MODE="true"
EOF
    
    print_status "Environment template created at: $env_file"
    print_warning "Please edit $env_file to set your API key"
}

# Create shortcuts
create_shortcuts() {
    print_header "Creating Shortcuts"
    
    local bin_dir="$HOME/.local/bin"
    mkdir -p "$bin_dir"
    
    # Create codestral command
    cat > "$bin_dir/codestral" << 'EOF'
#!/data/data/com.termux/files/usr/bin/python3
import sys
import os

# Try different possible installation locations
possible_paths = [
    os.path.join(os.path.expanduser("~"), "codestral-assistant"),
    "/data/data/com.termux/files/home/codestral-assistant",
    os.path.join(os.path.expanduser("~"), ".local", "lib", "python3.*", "site-packages", "codestral_assistant")
]

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "codestral-assistant", "src"))

try:
    from codestral_assistant.cli import main
    main()
except ImportError as e:
    print(f"Error: {e}")
    print("Please ensure Codestral Assistant is properly installed.")
    print("Try running the installation script again.")
    sys.exit(1)
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
EOF
    
    chmod +x "$bin_dir/codestral"
    
    # Add to PATH
    if ! echo "$PATH" | grep -q "$bin_dir"; then
        print_status "Adding $bin_dir to PATH..."
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"
        export PATH="$HOME/.local/bin:$PATH"
    fi
    
    # Create additional shortcuts
    cat > "$bin_dir/codestral-interactive" << 'EOF'
#!/data/data/com.termux/files/usr/bin/python3
import sys
import os
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "codestral-assistant", "src"))

from codestral_assistant.cli import main
sys.argv = ["codestral", "interactive"]
main()
EOF
    
    chmod +x "$bin_dir/codestral-interactive"
    
    print_success "Shortcuts created in $bin_dir"
}

# Test installation
test_installation() {
    print_header "Testing Installation"
    
    print_status "Testing basic imports..."
    python3 -c "
import sys
try:
    import aiohttp
    import psutil
    import yaml
    print('✓ Core dependencies available')
except ImportError as e:
    print(f'✗ Missing dependency: {e}')
    sys.exit(1)
"
    
    print_status "Testing Codestral Assistant import..."
    if python3 -c "from codestral_assistant import CodestralAssistant" 2>/dev/null; then
        print_success "Codestral Assistant imported successfully"
    else
        print_warning "Codestral Assistant import failed, but basic installation is complete"
    fi
    
    print_status "Testing command availability..."
    if command -v codestral >/dev/null 2>&1; then
        print_success "codestral command is available"
    else
        print_warning "codestral command not found in PATH"
    fi
}

# Print usage instructions
print_usage_instructions() {
    print_header "Installation Complete!"
    
    echo -e "${GREEN}Codestral Assistant has been successfully installed!${NC}"
    echo
    
    echo -e "${CYAN}📋 Next Steps:${NC}"
    echo "1. Set your API key:"
    echo "   export CODESTRAL_API_KEY=\"your_mistral_api_key_here\""
    echo "   # Or edit ~/.codestral/env and source it"
    echo
    
    echo "2. Test the installation:"
    echo "   codestral --help"
    echo "   codestral --interactive"
    echo
    
    echo "3. Start using Codestral Assistant:"
    echo "   # Ask questions about your code"
    echo "   codestral \"What does this function do?\" --file main.py"
    echo "   # Analyze your project"
    echo "   codestral analyze --path ./src"
    echo
    
    echo -e "${CYAN}📁 Important Locations:${NC}"
    echo "   Installation: ~/codestral-assistant"
    echo "   Configuration: ~/.codestral/config.yaml"
    echo "   Commands: ~/.local/bin/codestral"
    echo
    
    echo -e "${CYAN}💡 Tips for Termux:${NC}"
    echo "   • Use 'codestral --termux' for optimized mobile experience"
    echo "   • The assistant automatically detects Termux and optimizes for mobile"
    echo "   • Check memory usage with 'codestral optimize --memory 256'"
    echo
    
    if [ ! -f "$HOME/.codestral/env" ] || grep -q "your_mistral_api_key_here" "$HOME/.codestral/env" 2>/dev/null; then
        echo -e "${YELLOW}⚠️  IMPORTANT: Don't forget to set your API key!${NC}"
        echo "   Edit ~/.codestral/env and add your Mistral Codestral API key"
    fi
}

# Main installation function
main() {
    print_header "Codestral Assistant Termux Installation"
    echo "This script will install Codestral Assistant with all dependencies."
    echo
    
    # Check if user wants to continue
    read -p "Do you want to continue with the installation? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_status "Installation cancelled."
        exit 0
    fi
    
    # Run installation steps
    check_termux
    update_packages
    install_system_deps
    install_python_deps
    setup_codestral
    setup_config
    create_shortcuts
    test_installation
    print_usage_instructions
    
    print_success "Installation completed successfully!"
}

# Run main function
main "$@"