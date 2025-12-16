#!/usr/bin/env python3
"""
GitHub MCP Server Installation Script

This script installs and configures the GitHub MCP server for the No-Code Agent System.
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(cmd, check=True, capture_output=False):
    """Run a command and return the result"""
    try:
        if capture_output:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, check=check)
            return result.returncode == 0, result.stdout, result.stderr
        else:
            result = subprocess.run(cmd, shell=True, check=check)
            return result.returncode == 0, "", ""
    except subprocess.CalledProcessError as e:
        return False, "", str(e)


def check_nodejs():
    """Check if Node.js is installed"""
    print("Checking Node.js installation...")
    success, stdout, stderr = run_command("node --version", capture_output=True)
    if success:
        print(f"✅ Node.js found: {stdout.strip()}")
        return True
    else:
        print("❌ Node.js not found")
        return False


def check_npm():
    """Check if npm is installed"""
    print("Checking npm installation...")
    success, stdout, stderr = run_command("npm --version", capture_output=True)
    if success:
        print(f"✅ npm found: {stdout.strip()
    else:
        print("}")
        return True❌ npm not found")
        return False


def install_nodejs():
    """Install Node.js (instructions for different platforms)"""
    print("Installing Node.js...")
    
    system = sys.platform
    print(f"Detected system: {system}")
    
    if system == "linux":
        print("For Linux, please install Node.js using one of these methods:")
        print("  1. Using package manager:")
        print("     - Ubuntu/Debian: sudo apt install nodejs npm")
        print("     - CentOS/RHEL: sudo yum install nodejs npm")
        print("     - Arch: sudo pacman -S nodejs npm")
        print("  2. Using NodeSource repository:")
        print("     curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -")
        print("     sudo apt-get install -y nodejs")
        print("  3. Using Node Version Manager (nvm):")
        print("     curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash")
        print("     nvm install --lts")
        
    elif system == "darwin":  # macOS
        print("For macOS, please install Node.js using one of these methods:")
        print("  1. Using Homebrew:")
        print("     brew install node")
        print("  2. Download from: https://nodejs.org/")
        print("  3. Using nvm:")
        print("     curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash")
        print("     nvm install --lts")
        
    elif system == "win32":
        print("For Windows, please install Node.js using one of these methods:")
        print("  1. Download installer from: https://nodejs.org/")
        print("  2. Using Chocolatey: choco install nodejs")
        print("  3. Using winget: winget install OpenJS.NodeJS")
    
    return False


def install_github_mcp():
    """Install GitHub MCP server"""
    print("Installing GitHub MCP server...")
    
    # Try different installation methods
    methods = [
        "npm install -g @modelcontextprotocol/server-github",
        "npx -y npm install -g @modelcontextprotocol/server-github",
        "npm install @modelcontextprotocol/server-github"
    ]
    
    for method in methods:
        print(f"Trying: {method}")
        success, stdout, stderr = run_command(method, capture_output=True)
        if success:
            print("✅ GitHub MCP server installed successfully")
            return True
        else:
            print(f"❌ Failed: {stderr.strip()}")
    
    print("❌ All installation methods failed")
    return False


def verify_installation():
    """Verify GitHub MCP server installation"""
    print("Verifying installation...")
    
    # Check if the package is installed
    success, stdout, stderr = run_command(
        "npm list -g @modelcontextprotocol/server-github", 
        capture_output=True
    )
    
    if success:
        print("✅ GitHub MCP server is installed")
        return True
    else:
        print("❌ GitHub MCP server not found")
        return False


def create_wrapper_script():
    """Create a wrapper script for easy usage"""
    print("Creating GitHub MCP server wrapper script...")
    
    wrapper_content = '''#!/usr/bin/env python3
"""
GitHub MCP Server Wrapper
"""

import subprocess
import sys
import os

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="GitHub MCP Server")
    parser.add_argument("--token", required=True, help="GitHub token")
    parser.add_argument("--repository", help="Default repository")
    
    args = parser.parse_args()
    
    cmd = [
        "npx", "-y", "@modelcontextprotocol/server-github",
        "--github-token", args.token
    ]
    
    if args.repository:
        cmd.extend(["--repository", args.repository])
    
    print(f"Starting GitHub MCP server with command: {' '.join(cmd)}")
    subprocess.run(cmd)

if __name__ == "__main__":
    main()
'''
    
    try:
        wrapper_path = Path("github_mcp_wrapper.py")
        with open(wrapper_path, 'w') as f:
            f.write(wrapper_content)
        
        # Make it executable on Unix systems
        if os.name != 'nt':
            os.chmod(wrapper_path, 0o755)
        
        print(f"✅ Wrapper script created: {wrapper_path}")
        return True
    except Exception as e:
        print(f"❌ Failed to create wrapper script: {e}")
        return False


def test_mcp_server():
    """Test GitHub MCP server"""
    print("Testing GitHub MCP server...")
    
    # Try to run the MCP server with help
    try:
        result = subprocess.run([
            "npx", "-y", "@modelcontextprotocol/server-github", "--help"
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ GitHub MCP server is working")
            return True
        else:
            print(f"❌ MCP server test failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ MCP server test failed: {e}")
        return False


def main():
    """Main installation function"""
    print("GitHub MCP Server Installation Script")
    print("=" * 50)
    
    # Check prerequisites
    if not check_nodejs():
        if not install_nodejs():
            print("\n❌ Please install Node.js first and run this script again")
            return 1
    
    if not check_npm():
        print("❌ npm is required but not found")
        return 1
    
    # Install GitHub MCP server
    if not install_github_mcp():
        print("\n❌ Failed to install GitHub MCP server")
        return 1
    
    # Verify installation
    if not verify_installation():
        print("\n❌ Installation verification failed")
        return 1
    
    # Create wrapper script
    create_wrapper_script()
    
    # Test installation
    if test_mcp_server():
        print("\n🎉 GitHub MCP server installation completed successfully!")
        print("\nNext steps:")
        print("1. Add your GitHub token to config/settings.yaml")
        print("2. Enable GitHub integration by setting 'github.enabled: true'")
        print("3. Run the examples: python examples/github_integration.py")
        print("4. Use CLI: python cli.py github --help")
    else:
        print("\n⚠️  Installation completed but test failed")
        print("The MCP server may still work with your GitHub token")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())