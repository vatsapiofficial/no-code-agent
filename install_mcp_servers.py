#!/usr/bin/env python3
"""
MCP Servers Installation Script for No-Code Agent System

This script installs and configures Chrome DevTools MCP and Playwright MCP servers
with mobile optimization for lightweight devices like Android Termux.
"""

import subprocess
import sys
import os
import platform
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


def detect_environment():
    """Detect the current environment"""
    env_info = {
        'platform': platform.platform(),
        'system': platform.system(),
        'is_termux': False,
        'is_android': False,
        'is_mobile': False
    }
    
    # Check for Termux
    if (os.path.exists('/data/data/com.termux') or 
        os.environ.get('TERMUX_VERSION') is not None or
        'termux' in os.environ.get('PREFIX', '').lower()):
        env_info['is_termux'] = True
        env_info['is_android'] = True
        env_info['is_mobile'] = True
    
    # Check for Android
    elif (os.path.exists('/system/build.prop') or
          'android' in platform.platform().lower()):
        env_info['is_android'] = True
        env_info['is_mobile'] = True
    
    return env_info


def check_nodejs():
    """Check if Node.js is installed and get version"""
    print("Checking Node.js installation...")
    
    # Try node --version
    success, stdout, stderr = run_command("node --version", capture_output=True)
    if success:
        version = stdout.strip().replace('v', '')
        print(f"✅ Node.js found: {version}")
        
        # Check version compatibility
        major_version = int(version.split('.')[0])
        if major_version >= 18:
            print("✅ Node.js version is compatible")
            return True, version
        else:
            print(f"❌ Node.js version {version} is too old. Requires v18+")
            return False, version
    
    print("❌ Node.js not found")
    return False, None


def check_npm():
    """Check if npm is installed"""
    print("Checking npm installation...")
    success, stdout, stderr = run_command("npm --version", capture_output=True)
    if success:
        version = stdout.strip()
        print(f"✅ npm found: {version}")
        return True, version
    else:
        print("❌ npm not found")
        return False, None


def install_nodejs():
    """Install Node.js based on platform"""
    print("Installing Node.js...")
    
    env_info = detect_environment()
    system = env_info['platform'].lower()
    
    if env_info['is_termux']:
        print("Termux detected. Installing Node.js via pkg...")
        success, stdout, stderr = run_command("pkg install -y nodejs npm", capture_output=True)
        if success:
            print("✅ Node.js installed via pkg")
            return True
        else:
            print(f"❌ Failed to install Node.js: {stderr}")
            return False
    
    elif 'linux' in system:
        print("Linux detected. Installing Node.js via NodeSource...")
        
        # Add NodeSource repository
        curl_cmd = "curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -"
        success, stdout, stderr = run_command(curl_cmd, capture_output=True)
        
        if success:
            # Install Node.js
            install_cmd = "sudo apt-get install -y nodejs"
            success, stdout, stderr = run_command(install_cmd, capture_output=True)
            if success:
                print("✅ Node.js installed via NodeSource")
                return True
            else:
                print(f"❌ Node.js installation failed: {stderr}")
                return False
        else:
            print(f"❌ Failed to add NodeSource repository: {stderr}")
            return False
    
    elif 'darwin' in system:  # macOS
        print("macOS detected. Installing Node.js via Homebrew...")
        success, stdout, stderr = run_command("brew install node", capture_output=True)
        if success:
            print("✅ Node.js installed via Homebrew")
            return True
        else:
            print(f"❌ Failed to install Node.js via Homebrew: {stderr}")
            return False
    
    elif 'win' in system:
        print("Windows detected. Please install Node.js manually:")
        print("  1. Download from: https://nodejs.org/")
        print("  2. Run the installer")
        print("  3. Restart your terminal")
        return False
    
    else:
        print(f"❌ Unknown platform: {system}")
        print("Please install Node.js manually from https://nodejs.org/")
        return False


def install_chrome_devtools_mcp():
    """Install Chrome DevTools MCP server"""
    print("Installing Chrome DevTools MCP server...")
    
    # Try direct installation
    methods = [
        "npm install -g chrome-devtools-mcp",
        "npx -y npm install -g chrome-devtools-mcp"
    ]
    
    env_info = detect_environment()
    
    # Add mobile optimizations for Termux
    if env_info['is_termux']:
        print("Applying Termux optimizations...")
        methods = [
            "npm install -g --no-optional chrome-devtools-mcp",
            "npx -y npm install -g --no-optional chrome-devtools-mcp"
        ]
    
    for method in methods:
        print(f"Trying: {method}")
        success, stdout, stderr = run_command(method, capture_output=True)
        if success:
            print("✅ Chrome DevTools MCP server installed successfully")
            return True
        else:
            print(f"❌ Failed: {stderr.strip()}")
    
    print("❌ All installation methods failed")
    return False


def install_playwright_mcp():
    """Install Playwright MCP server"""
    print("Installing Playwright MCP server...")
    
    # Try direct installation
    methods = [
        "npm install -g @playwright/mcp",
        "npx -y npm install -g @playwright/mcp"
    ]
    
    env_info = detect_environment()
    
    # Add mobile optimizations for Termux
    if env_info['is_termux']:
        print("Applying Termux optimizations...")
        methods = [
            "npm install -g --no-optional @playwright/mcp",
            "npx -y npm install -g --no-optional @playwright/mcp"
        ]
    
    for method in methods:
        print(f"Trying: {method}")
        success, stdout, stderr = run_command(method, capture_output=True)
        if success:
            print("✅ Playwright MCP server installed successfully")
            return True
        else:
            print(f"❌ Failed: {stderr.strip()}")
    
    print("❌ All installation methods failed")
    return False


def install_playwright_browsers():
    """Install Playwright browsers (optional, skip for mobile)"""
    env_info = detect_environment()
    
    if env_info['is_mobile'] or env_info['is_termux']:
        print("Skipping browser installation for mobile optimization")
        return True
    
    print("Installing Playwright browsers...")
    try:
        success, stdout, stderr = run_command("npx playwright install --with-deps", capture_output=True)
        if success:
            print("✅ Playwright browsers installed successfully")
            return True
        else:
            print(f"⚠️  Browser installation failed (can run headless): {stderr}")
            return True  # Don't fail the whole installation
    except Exception as e:
        print(f"⚠️  Browser installation error: {e}")
        return True  # Don't fail the whole installation


def verify_installation():
    """Verify MCP server installations"""
    print("Verifying installations...")
    
    # Check Chrome DevTools MCP
    success, stdout, stderr = run_command("npx chrome-devtools-mcp@latest --help", capture_output=True, check=False)
    if success:
        print("✅ Chrome DevTools MCP server is working")
    else:
        print("❌ Chrome DevTools MCP server verification failed")
    
    # Check Playwright MCP
    success, stdout, stderr = run_command("npx @playwright/mcp@latest --help", capture_output=True, check=False)
    if success:
        print("✅ Playwright MCP server is working")
    else:
        print("❌ Playwright MCP server verification failed")
    
    return True


def create_mcp_config():
    """Create MCP configuration file"""
    print("Creating MCP configuration...")
    
    config_content = '''{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest"]
    },
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest"]
    }
  }
}'''
    
    try:
        config_path = Path("mcp-config.json")
        with open(config_path, 'w') as f:
            f.write(config_content)
        print(f"✅ MCP configuration created: {config_path}")
        return True
    except Exception as e:
        print(f"❌ Failed to create MCP configuration: {e}")
        return False


def create_mobile_optimization_script():
    """Create mobile optimization helper script"""
    print("Creating mobile optimization helper...")
    
    script_content = '''#!/usr/bin/env python3
"""
Mobile Optimization Helper for MCP Servers
"""

import os
import subprocess
from pathlib import Path


def optimize_for_mobile():
    """Apply mobile optimizations"""
    print("Applying mobile optimizations...")
    
    # Set environment variables for mobile
    env_vars = {
        'CHROME_FLAGS': '--disable-web-security --disable-features=VizDisplayCompositor --no-sandbox --disable-dev-shm-usage',
        'NODE_OPTIONS': '--max-old-space-size=512',
        'PLAYWRIGHT_BROWSERS_PATH': './temp/browsers',
        'PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD': '1'
    }
    
    for key, value in env_vars.items():
        os.environ[key] = value
        print(f"Set {key}={value}")
    
    print("✅ Mobile optimizations applied")


def create_temp_directories():
    """Create temporary directories for mobile"""
    temp_dirs = ['temp', 'temp/browsers', 'temp/cache', 'temp/logs']
    
    for dir_name in temp_dirs:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"Created directory: {dir_name}")


if __name__ == "__main__":
    optimize_for_mobile()
    create_temp_directories()
    print("Mobile optimization setup complete!")
'''
    
    try:
        script_path = Path("mobile_optimize.py")
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        # Make executable on Unix systems
        if os.name != 'nt':
            os.chmod(script_path, 0o755)
        
        print(f"✅ Mobile optimization script created: {script_path}")
        return True
    except Exception as e:
        print(f"❌ Failed to create mobile optimization script: {e}")
        return False


def test_mcp_servers():
    """Test MCP server functionality"""
    print("Testing MCP server functionality...")
    
    # Test Chrome DevTools MCP
    try:
        result = subprocess.run([
            "npx", "-y", "chrome-devtools-mcp@latest", "--help"
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ Chrome DevTools MCP server test passed")
        else:
            print(f"❌ Chrome DevTools MCP server test failed: {result.stderr}")
    except Exception as e:
        print(f"❌ Chrome DevTools MCP server test error: {e}")
    
    # Test Playwright MCP
    try:
        result = subprocess.run([
            "npx", "-y", "@playwright/mcp@latest", "--help"
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ Playwright MCP server test passed")
        else:
            print(f"❌ Playwright MCP server test failed: {result.stderr}")
    except Exception as e:
        print(f"❌ Playwright MCP server test error: {e}")


def show_usage_instructions():
    """Show usage instructions"""
    print("\n" + "=" * 60)
    print("MCP SERVERS INSTALLATION COMPLETE!")
    print("=" * 60)
    
    print("\n📋 Next Steps:")
    print("1. Enable browser automation in config/settings.yaml:")
    print("   browser_automation:")
    print("     enabled: true")
    
    print("\n2. For mobile devices (Termux), run:")
    print("   python mobile_optimize.py")
    
    print("\n3. Test the installation:")
    print("   python examples/browser_automation.py")
    
    print("\n4. Use CLI commands:")
    print("   python cli.py interactive")
    print("   # Then use: browser-status, browser-navigate <url>")
    
    print("\n5. Configure your AI client with mcp-config.json if needed")
    
    print("\n🌐 Available Features:")
    print("- Chrome DevTools MCP: Performance tracing, debugging, network monitoring")
    print("- Playwright MCP: Browser automation, accessibility testing, mobile testing")
    print("- Mobile optimization for lightweight devices")
    print("- Auto device detection and resource management")
    
    print("\n📱 Mobile Support:")
    print("- Android Termux optimization")
    print("- Resource constraints handling")
    print("- Battery optimization features")
    print("- Headless browser operation")


def main():
    """Main installation function"""
    print("MCP Servers Installation Script")
    print("=" * 50)
    
    # Detect environment
    env_info = detect_environment()
    print(f"Environment detected:")
    print(f"  Platform: {env_info['platform']}")
    print(f"  System: {env_info['system']}")
    print(f"  Termux: {'Yes' if env_info['is_termux'] else 'No'}")
    print(f"  Mobile: {'Yes' if env_info['is_mobile'] else 'No'}")
    
    # Check prerequisites
    nodejs_ok, nodejs_version = check_nodejs()
    npm_ok, npm_version = check_npm()
    
    if not nodejs_ok:
        if not install_nodejs():
            print("\n❌ Failed to install Node.js. Please install manually and retry.")
            return 1
    
    if not npm_ok:
        print("❌ npm is required but not found")
        return 1
    
    # Install MCP servers
    chrome_success = install_chrome_devtools_mcp()
    playwright_success = install_playwright_mcp()
    
    if not chrome_success and not playwright_success:
        print("\n❌ Failed to install any MCP servers")
        return 1
    
    # Install browsers (optional, skip for mobile)
    install_playwright_browsers()
    
    # Create configuration files
    create_mcp_config()
    create_mobile_optimization_script()
    
    # Verify installation
    verify_installation()
    test_mcp_servers()
    
    # Show instructions
    show_usage_instructions()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())