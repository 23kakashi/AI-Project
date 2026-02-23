from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# 1. Configuration for connecting to the MCP Server. This should match the configuration in mcp_server.py

server_params = StdioServerParameters(
    command="python",
    args=["mcp_server.py"],
)

async def run_mcp_agent():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()

            print("Agent: Checking system health via MCP...")

            # Call the MCP tool to get system stats
            result = await session.call_tool("get_system_stats", arguments={})

            # Extract the content from the tool result
            if result.content and len(result.content) > 0:
                tool_output = result.content[0].text
            else:
                tool_output = str(result)
          
            print(f"System Stats:\n{tool_output}")
            
            # Create the AI to summarize the stats
            llm = ChatOllama(model="llama3.2:latest", temperature=0)
            response = llm.invoke([HumanMessage(content=f"The system stats are:\n{tool_output}\n\nSummarize this for the user in 2-3 sentences.")])
            print(f"\nAgent Summary:\n{response.content}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(run_mcp_agent())