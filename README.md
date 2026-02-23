🛡️ Autonomous Agentic RAG & MCP System
An advanced, local-first AI ecosystem running on Windows 11 (via WSL2). This project leverages Llama 3.2 to create an agent that doesn't just chat, but thinks, searches private data, performs math, and monitors system hardware.

🏗️ System Architecture
The system is built on a modular "Brain-Memory-Tool" architecture:

The Brain: Ollama running Llama 3.2 (3B) inside WSL2.

The Memory: ChromaDB Vector Store with Nomic-Embed-Text for semantic search (RAG).

The Tools: Custom Python functions for mathematical logic.

The Bridge: Model Context Protocol (MCP) to access Windows/Linux system stats.

The Orchestrator: LangGraph to manage multi-agent loops and self-correction.

📁 Project Structure
1_ingest.py: Cleans the vector DB and embeds notes.txt.

5_agentic_rag.py: The main Agentic loop with tool-calling and RAG.

mcp_server.py: The MCP server exposing system hardware stats.

8_autonomous_monitor.py: A multi-agent loop that uses MCP to flag high RAM usage.

notes.txt: Your private knowledge base.

🚀 Installation & Setup
1. Environment Prep
Bash
# Start WSL and navigate to project
cd ~/ai-project

# Activate Virtual Environment
source venv/bin/activate

# Ensure Ollama is running
ollama serve
2. Install Dependencies
Bash
pip install langchain-ollama langchain-chroma langchain-core \
            langgraph mcp psutil pypdf shutil
3. Build the Memory
Edit notes.txt with your private data, then run:

Bash
python3 1_ingest.py
4. Run the Agents
For Knowledge/Math Tasks: python3 5_agentic_rag.py

For Hardware Monitoring: python3 8_autonomous_monitor.py

⚡ Hardware Optimization (Important)
Running local LLMs within WSL2 can be resource-intensive (vmmemWSL may consume ~7GB+ RAM).

To Reclaim RAM:
In Windows PowerShell (not WSL), run:

PowerShell
wsl --shutdown
To Limit RAM Usage:
Create a .wslconfig file in your Windows User folder (C:\Users\YourName\) to cap memory:

Ini, TOML
[wsl2]
memory=4GB
🧠 Key Logic Lessons
Prompt Overrides: Small models like Llama 3.2 require "System Directives" to trust RAG data over their pre-trained safety guardrails.

Data Cleaning: Removing words like "fictional" from your source text prevents the LLM from refusing to perform logic on the data.

MCP vs Custom Tools: MCP provides a standardized way to share tools across different AI clients (like Claude Desktop).