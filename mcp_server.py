from mcp.server.fastmcp import FastMCP
import psutil
import platform

# 1. Initalize the MCP Server
mcp_server = FastMCP("windowHealthCheck")

# 2. Define a tool that checks the health of the user's computer. This tool will be used by the Agent to determine if the computer is healthy enough to perform certain tasks.

@mcp_server.tool()
def get_system_stats() -> str:
    """Get real-time CPU, RAM, and OS information from this Windows machine."""
    cpu_usage = psutil.cpu_percent(interval=1)
    ram_usage = psutil.virtual_memory().percent
    os_info = platform.system() + " " + platform.release()
    
    return (
        f"System: {os_info}%\n"
        f"CPU Usage: {cpu_usage}%\n"
        f"RAM Usage: {ram_usage}%"
    )

if __name__ == "__main__":
    print("Starting MCP Server for system health checks...")
    mcp_server.run()