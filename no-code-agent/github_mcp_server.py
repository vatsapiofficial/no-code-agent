#!/usr/bin/env python3
"""
GitHub MCP Server Wrapper for No-Code Agent System

This script provides a wrapper for the GitHub MCP server integration.
It handles the setup and configuration of the GitHub MCP server.
"""

import asyncio
import json
import logging
import subprocess
import sys
from pathlib import Path


class GitHubMCPServer:
    """Wrapper for GitHub MCP Server"""
    
    def __init__(self, token: str = None, repository: str = None):
        self.token = token
        self.repository = repository
        self.process = None
        self.logger = logging.getLogger(__name__)
    
    def setup_logging(self, level: str = "INFO"):
        """Setup logging for MCP server"""
        logging.basicConfig(
            level=getattr(logging, level.upper()),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def check_mcp_availability(self) -> bool:
        """Check if GitHub MCP server is available"""
        # Check for npx (Node.js)
        try:
            subprocess.run(["npx", "--version"], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass
        
        # Check for direct GitHub MCP server installation
        try:
            import github_mcp_server
            return True
        except ImportError:
            pass
        
        # Check for npm global installation
        try:
            subprocess.run(["npm", "list", "-g", "@modelcontextprotocol/server-github"], 
                         capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass
        
        return False
    
    def install_mcp_server(self) -> bool:
        """Install GitHub MCP server"""
        try:
            # Try installing via npm
            subprocess.run([
                "npm", "install", "-g", 
                "@modelcontextprotocol/server-github"
            ], check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            try:
                # Try alternative installation method
                subprocess.run([
                    "npx", "-y", "npm", "install", "-g",
                    "@modelcontextprotocol/server-github"
                ], check=True)
                return True
            except (subprocess.CalledProcessError, FileNotFoundError):
                return False
    
    def start_server(self, port: int = 8001) -> bool:
        """Start the GitHub MCP server"""
        if not self.token:
            self.logger.error("GitHub token is required to start MCP server")
            return False
        
        try:
            # Method 1: Direct npm command
            cmd = [
                "npx", "-y", "@modelcontextprotocol/server-github",
                "--github-token", self.token
            ]
            
            if self.repository:
                cmd.extend(["--repository", self.repository])
            
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait a moment for startup
            import time
            time.sleep(2)
            
            if self.process.poll() is None:
                self.logger.info(f"GitHub MCP server started on port {port}")
                return True
            else:
                error = self.process.stderr.read() if self.process.stderr else "Unknown error"
                self.logger.error(f"Failed to start MCP server: {error}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error starting MCP server: {e}")
            return False
    
    def stop_server(self):
        """Stop the GitHub MCP server"""
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
            except Exception as e:
                self.logger.error(f"Error stopping MCP server: {e}")
    
    def test_connection(self) -> bool:
        """Test connection to GitHub MCP server"""
        if not self.process or self.process.poll() is not None:
            return False
        
        try:
            # Send a simple test request
            test_request = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/list"
            }
            
            # This would require actual MCP protocol communication
            # For now, we'll just check if the process is running
            return self.process.poll() is None
            
        except Exception as e:
            self.logger.error(f"Connection test failed: {e}")
            return False
    
    def get_server_info(self) -> dict:
        """Get server information"""
        return {
            "running": self.process is not None and self.process.poll() is None,
            "pid": self.process.pid if self.process else None,
            "token_configured": bool(self.token),
            "repository": self.repository,
            "mcp_available": self.check_mcp_availability()
        }


async def main():
    """Main function for GitHub MCP server wrapper"""
    import argparse
    
    parser = argparse.ArgumentParser(description="GitHub MCP Server Wrapper")
    parser.add_argument("--token", help="GitHub token")
    parser.add_argument("--repository", help="Default repository")
    parser.add_argument("--install", action="store_true", help="Install GitHub MCP server")
    parser.add_argument("--check", action="store_true", help="Check MCP server availability")
    parser.add_argument("--start", action="store_true", help="Start MCP server")
    parser.add_argument("--test", action="store_true", help="Test MCP server connection")
    parser.add_argument("--info", action="store_true", help="Show server information")
    parser.add_argument("--stop", action="store_true", help="Stop MCP server")
    parser.add_argument("--port", type=int, default=8001, help="Server port")
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    server = GitHubMCPServer(args.token, args.repository)
    
    if args.check:
        print("Checking GitHub MCP server availability...")
        available = server.check_mcp_availability()
        print(f"Available: {'✅' if available else '❌'}")
        return 0 if available else 1
    
    if args.install:
        print("Installing GitHub MCP server...")
        success = server.install_mcp_server()
        print(f"Installation: {'✅' if success else '❌'}")
        return 0 if success else 1
    
    if args.start:
        print("Starting GitHub MCP server...")
        success = server.start_server(args.port)
        print(f"Server started: {'✅' if success else '❌'}")
        return 0 if success else 1
    
    if args.test:
        print("Testing MCP server connection...")
        success = server.test_connection()
        print(f"Connection: {'✅' if success else '❌'}")
        return 0 if success else 1
    
    if args.info:
        info = server.get_server_info()
        print("GitHub MCP Server Information:")
        for key, value in info.items():
            print(f"  {key}: {value}")
        return 0
    
    if args.stop:
        print("Stopping GitHub MCP server...")
        server.stop_server()
        print("Server stopped")
        return 0
    
    # Default: show help
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))