# 🛡️ Autonomous 
gentic RAG & MCP System

An advanced, **local-first AI ecosystem** running on **Windows 11 (via WSL2)**.

This project leverages **Llama 3.2** to create an agent that doesn’t just chat — it:

- 🧠 Thinks and self-corrects  
- 🔎 Searches private data (RAG)  
- 🧮 Performs mathematical reasoning  
- 🖥️ Monitors system hardware  

A<img width="1275" height="1022" alt="Screenshot 2026-02-23 142428" src="https://github.com/user-attachments/assets/14f06795-9637-443f-b91e-0ea8eea19ba6" />

---

## 🏗️ System Architecture

The system follows a modular **Brain–Memory–Tool** architecture:

### 🧠 The Brain
- Ollama running Llama 3.2 (3B) inside WSL2

### 🗂️ The Memory
- ChromaDB vector store  
- Nomic-Embed-Text embeddings  
- Enables semantic search (RAG)

### 🛠️ The Tools
- Custom Python functions for mathematical logic

### 🌉 The Bridge
- Model Context Protocol (MCP)  
- Access to Windows/Linux system stats

### 🔁 The Orchestrator
- LangGraph  
- Manages multi-agent loops and self-correction

---

## 📁 Project Structure

```
.
├── 1_ingest.py               # Cleans vector DB and embeds notes.txt
├── 5_agentic_rag.py          # Main agentic loop with tool-calling + RAG
├── mcp_server.py             # MCP server exposing hardware stats
├── 8_autonomous_monitor.py   # Multi-agent RAM monitoring loop
└── notes.txt                 # Private knowledge base
```

---

## 🚀 Installation & Setup

### 1️⃣ Environment Preparation

```bash
# Start WSL and navigate to project
cd ~/ai-project

# Activate virtual environment
source venv/bin/activate

# Ensure Ollama is running
ollama serve
```

### 2️⃣ Install Dependencies

```bash
pip install langchain-ollama langchain-chroma langchain-core \
            langgraph mcp psutil pypdf shutil
```

### 3️⃣ Build the Memory (RAG Index)

1. Edit `notes.txt` with your private data  
2. Run:

```bash
python3 1_ingest.py
```

### 4️⃣ Run the Agents

#### 🧠 Knowledge / Math Tasks

```bash
python3 5_agentic_rag.py
```

#### 🖥️ Hardware Monitoring

```bash
python3 8_autonomous_monitor.py
```

---

## ⚡ Hardware Optimization (Important)

Running local LLMs inside WSL2 can be resource-intensive  
(`vmmemWSL` may consume ~7GB+ RAM).

### 🔄 Reclaim RAM

Run in **Windows PowerShell (not WSL)**:

```powershell
wsl --shutdown
```

### 🧱 Limit RAM Usage

Create a `.wslconfig` file in:

```
C:\Users\YourName\
```

Add:

```ini
[wsl2]
memory=4GB
```

Then restart WSL.

---

## 🧠 Key Logic Lessons

### 1️⃣ Prompt Overrides
Small models like Llama 3.2 require strong **System Directives** to:
- Trust RAG data  
- Override pre-trained safety guardrails when appropriate  

### 2️⃣ Data Cleaning
Removing words like `"fictional"` from source text prevents the LLM from:
- Refusing logical reasoning  
- Misclassifying structured data  

### 3️⃣ MCP vs Custom Tools
- **Custom Tools** → Project-specific logic  
- **MCP** → Standardized tool-sharing across AI clients  

---

## 🎯 What This Project Demonstrates

- Agentic RAG pipelines  
- Tool-calling LLM architecture  
- Multi-agent self-correction loops  
- Local-first AI system design  
- Hardware-aware AI monitoring  
