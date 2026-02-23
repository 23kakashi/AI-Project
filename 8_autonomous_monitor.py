import asyncio
from typing import Annotated, TypedDict, Sequence
import operator
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, BaseMessage, SystemMessage
from langgraph.graph import StateGraph, END
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# 1. State Definitions: Define the states that the agent can be in. Each state represents a different step in the process of checking the system health and summarizing it for the user.

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    system_data: str

llm = ChatOllama(model="llama3.2:latest", temperature=0)

# 2. Agent Node 1: The hardware sensor (Uses MCP to get system stats)
async def sensor_node(state: AgentState):
    print("\n Agent: Checking system health via MCP...")
    server_params = StdioServerParameters(command="python", args=["mcp_server.py"])

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool("get_system_stats", arguments={})
            if result.content and len(result.content) > 0:
                tool_output = result.content[0].text
            else:
                tool_output = str(result)
            state["system_data"] = tool_output
            print(f"System Stats:\n{tool_output}")
    return state

# 3. Agent Node 2: The Analyst (Uses LLM to summarize the system stats for the user)
def analyst_node(state: AgentState):
    print("\n Agent: Analyzing system health...")
    
    messages = [
        SystemMessage(content="You are a system health analyst. Analyze and summarize system data for users."),
        HumanMessage(content=f"Please analyze this system data and provide a summary:\n\n{state['system_data']}")
    ]
    
    response = llm.invoke(messages)
    print(f"Analysis Result:\n{response.content}")
    state["messages"] = list(state["messages"]) + [response]
    return state

# 4. State Graph: Define the flow of the agent through the different states. The agent starts in the "sensor_node" state, where it gets the system stats. Then it transitions to the "analyst_node" state, where it analyzes the stats and generates a summary for the user. Finally, it transitions to the END state, which signifies that the process is complete.

workflow = StateGraph(AgentState)
workflow.add_node("sensor_node", sensor_node)
workflow.add_node("analyst_node", analyst_node)

workflow.set_entry_point("sensor_node")
workflow.add_edge("sensor_node", "analyst_node")
workflow.add_edge("analyst_node", END)

app = workflow.compile()

# 5. Run the Agent: Finally, we run the agent by invoking the compiled workflow. This will execute the defined states in order and produce the final output for the user.

async def main():
    print("\n" + "="*50)
    print("Agent Online! (Press Ctrl+C to stop)")
    print("="*50 + "\n")
    async for chunk in app.astream({"messages": [], "system_data": ""}):
        for node, value in chunk.items():
            if "messages" in value and value["messages"]:
                print(f"\nAgent Message: {value['messages'][-1].content}\n")


if __name__ == "__main__":
    asyncio.run(main())