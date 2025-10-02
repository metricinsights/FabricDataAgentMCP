#!/usr/bin/env python3
"""
Run MCP Server
"""

import os
import sys
import socket
from dotenv import load_dotenv


# Load environment variables
load_dotenv()


def get_local_ip():
    """Get the local IP address for external connections"""
    try:
        # Connect to a remote address to determine local IP
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"


def main():
    """Main function to run the MCP server"""
    try:
        # Get configuration
        host = os.getenv("MCP_HOST", "0.0.0.0")
        port = int(os.getenv("MCP_PORT", 8010))

        # Get local IP for external connections
        local_ip = get_local_ip()
        
        print("🚀 Starting FDA MCP Server...")
        print("=" * 60)
        print(f"Host: {host}")
        print(f"Port: {port}")
        print("=" * 60)
        
        if host == "0.0.0.0":
            print(f"🌐 External Access: http://{local_ip}:{port}")
            print(f"🔗 Local Access: http://localhost:{port}")
        else:
            print(f"🔗 Access URL: http://{host}:{port}")
        
        print("=" * 60)
        print("📋 Available Tools:")
        print("  • health_check - Check server and dependencies health")
        print("  • ask_fabric - Ask questions to Fabric Data Agent")
        print("=" * 60)
        print("⏹️  Press Ctrl+C to stop the server")
        print("=" * 60)

        # Import the MCP module
        from fabric_data_agent_mcp import run_mcp

        # Run the MCP server
        run_mcp(host, port)
        
    except ImportError as e:
        print(f"❌ Error importing: {e}")
        print("Make sure all dependencies are installed: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
