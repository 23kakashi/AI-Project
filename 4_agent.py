from langchain_core.tools import tool
from langchain_ollama import ChatOllama
from langchain.agents import create_agent

# 1. Define the tools that the agent can use.

@tool
def calculate_multiply(a: float, b: float) -> float:
    """Multiplies two numbers together. Use this for any multiplication questions."""
    print(f"\n --> [Tool Triggered] Computing {a} * {b}")
    return a * b

@tool
def calculate_add(a: float, b: float) -> float:
    """Adds two numbers together. Use this for any addition questions."""
    print(f"\n --> [Tool Triggered] Computing {a} + {b}")
    return a + b


tools = [calculate_multiply, calculate_add]

# 2. Create the agent and give it access to the tools.
llm = ChatOllama(model="llama3.2:latest")
agent_executor = create_agent(llm, tools)

# 3 Test out the agent with some questions.

print("\n" + "="*50)
print("Agent Online! (Press Ctrl+C to stop)")
print("="*50 + "\n")

user_input = "what is 1234 multiplied by 5678?"
print(f"You: {user_input}")
print("\nAgent is thinking...\n")

# send the message to the Agent
response = agent_executor.invoke({"messages": [("user", user_input)]})

#Print the final generated answer
print(f"\nAgent: {response['messages'][-1].content}\n")
