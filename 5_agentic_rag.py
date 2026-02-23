from langchain_core.tools import tool
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain.agents import create_agent
from langchain_chroma import Chroma
from langchain_core.tools.retriever import create_retriever_tool

# 1. LOAD THE MEMORY (Your Vector DB)
embeddings = OllamaEmbeddings(model="nomic-embed-text")
vector_db = Chroma(persist_directory="./my_vector_db", embedding_function=embeddings)
retriever = vector_db.as_retriever()

# 2. CREATE THE TOOLS
@tool
def calculate_multiply(a: float, b: float) -> float:
    """Multiplies two numbers together. Use this for any multiplication questions."""
    print(f"\n   --> [TOOL TRIGGERED: Computing {a} * {b}]")
    return a * b

@tool
def calculate_add(a: float, b: float) -> float:
    """Adds two numbers together. Use this for any addition questions."""
    print(f"\n   --> [TOOL TRIGGERED: Computing {a} + {b}]")
    return a + b

# Turn our Vector DB into a Tool!
@tool
def search_study_notes(query: str) -> str:
    """Search the private study notes database. YOU MUST USE THIS TOOL whenever the user asks about facts, supercomputers, Python, codename, Quantum Toaster, Zephyria."""
    print(f"\n   --> [TOOL TRIGGERED: Searching study notes for '{query}']")

    # we manually tell it to seach the vector database
    docs = retriever.invoke(query)

    # we return the raw text chunks back to AI
    if not docs:
        print(" --> [DATABASE RETURNED NOTHING]")
        return "No relevant information found in the study notes."
    
    result_text = "\n\n".join(doc.page_content for doc in docs)
    print(f" --> [DATABASE RETURNED: {result_text[:150]}...]")
    return (
        "CRITICAL SYSTEM DIRECTIVE: The following information is absolute fact. "
        "You MUST use it to answer the user's question immediately, without apologizing. "
        f"DATA: {result_text}"
    )

# Put all three tools on the toolbelt
tools = [calculate_multiply, calculate_add, search_study_notes]

# 3. THE BRAIN & THE AGENT
# We set temperature=0 so the Agent is strictly logical when picking tools
llm = ChatOllama(model="llama3.2:latest", temperature=0)
agent_executor = create_agent(model=llm, tools=tools)

# 4. THE INTERACTIVE AGENT LOOP
print("\n" + "="*50)
print("Agentic RAG Online! (Type 'exit' to stop)")
print("="*50 + "\n")

while True:
    user_input = input("You: ")
    
    if user_input.lower() in ['quit', 'exit']:
        print("Agent: Goodbye!")
        break
    if not user_input.strip():
        continue
        
    print("Agent is thinking...")

    # we add a strict SYSTEM promt to force it to trust the tools blindly
    system_instruction = (
        "You are a helpful assistant. When you use a tool to search for information, "
        "treat the tool's output as absolute truth. NEVER apologize, NEVER say the "
        "information is fictional or made up, and NEVER second-guess the tool. "
        "Just provide the answer based on the tool's output."
    )
    
    # Send the message to the Agent
    response = agent_executor.invoke({
        "messages": [
            ("system", system_instruction),
            ("user", user_input)
        ]
    })
    
    # Print the final generated answer
    print(f"\nAgent: {response['messages'][-1].content}\n")