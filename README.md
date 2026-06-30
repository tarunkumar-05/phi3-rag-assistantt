# Offline AI Assistant: End-to-End Local RAG Engine

Welcome to the official documentation for the **Offline AI Assistant**. This is a completely self-contained AI chat application that runs 100% on your local hardware. No internet connection is required to generate responses, and no data is ever sent to third-party servers.

## 🎯 Problem Statement & Motivation

Cloud-based AI solutions (like ChatGPT) are incredibly powerful, but they fall short for certain critical enterprise use cases. This system was built to address four massive problem statements:

1. **Strict Privacy Regulations:** Many companies deal with highly sensitive data (healthcare, legal, proprietary code) that legally cannot be sent to third-party cloud servers (OpenAI, Anthropic). This system runs 100% locally; no data ever leaves the machine.
2. **Latency Requirements:** Relying on cloud APIs introduces network round-trips, which can cause unacceptable latency for real-time applications. By running locally, inference starts instantly.
3. **Cost Constraints at Scale:** Paying per-token for API usage scales linearly with usage. A localized model has a fixed hardware cost, making it infinitely cheaper for high-volume enterprise usage.
4. **Network Reliability:** Local environments (or remote locations) may have spotty or non-existent internet connections. This offline system guarantees 100% uptime regardless of internet status.

---

## 🌟 Core Features
- **Privacy First:** Fully offline execution.
- **RAG (Retrieval-Augmented Generation):** Upload your own PDF documents and chat with them in real-time.
- **Persistent Memory:** All chat sessions are automatically saved to SQLite and retrievable via a sidebar.
- **Dynamic Personas:** Switch between different AI behaviors (Default, Coder, Analyst) instantly.
- **Hardware Optimized:** Specifically tuned to run smoothly on machines with limited resources (like 8GB RAM).

---

## 🛠️ Technology Stack

This application is built using a modern, decoupled architecture:

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend UI** | React + Vite | The sleek, "Cyber-Glass" interface you interact with. |
| **Backend API** | Python (FastAPI) | The gateway that connects the UI to the AI and databases. |
| **Local AI Engine** | Ollama | The execution environment running the AI models locally. |
| **Language Model** | Phi-3 | Microsoft's highly efficient, low-memory AI model. |
| **Memory Database** | SQLite | Stores all chat histories permanently (`assistant_memory.db`). |
| **Vector Database** | ChromaDB | Stores mathematical embeddings of your PDFs for semantic search. |

---

## 🏗️ System Architecture & How We Built It

We engineered this system from the ground up to solve the constraints of local hardware (specifically, optimizing it to run on just 8GB of RAM). 

![Architecture Diagram](./architecture.png)

### The Step-by-Step Flow
1. **The Request:** You type a message or upload a PDF in the React UI.
2. **The Gateway:** The message is sent to the FastAPI backend.
3. **Context Assembly:** FastAPI fetches your chat history from SQLite and searches for relevant PDF excerpts in ChromaDB.
4. **Generation:** The context and your message are combined into a prompt and sent to Ollama, which runs the `phi3` model to generate the answer.
5. **The Stream:** The AI's response is streamed word-by-word back through FastAPI directly to your screen.

### The Optimization Strategy
To make this heavy pipeline run on consumer hardware, we dropped standard heavy models (like Mistral) and implemented Microsoft's `Phi-3` via Ollama. We decoupled the front-end stream from the database writes using async Python, ensuring that the UI never freezes while the backend is processing vectors.

---

## 🚀 How to Run the Application

If you are on Windows, you can launch the entire stack (FastAPI, React, and browser) with a single click:

1. Clone this repository.
2. Ensure you have Python, Node.js, and Ollama installed.
3. Ensure you have pulled the phi3 model via Ollama (`ollama run phi3`).
4. Double-click the **`start_assistant.bat`** file.

**What the script does automatically:**
- Hunts down and kills any "ghost" servers from previous sessions that might cause port conflicts.
- Opens a background terminal and starts your FastAPI Python backend on port 8000.
- Opens a second background terminal and starts your React frontend on port 5173.
- Waits exactly 8 seconds to give the AI engine time to boot up.
- Automatically launches your default web browser straight to the UI.

*(Alternatively, you can manually run `uvicorn app.main:app --host 0.0.0.0 --port 8000` for the backend and `npm run dev` for the frontend).*

---

## 📂 Directory Structure

```text
offline_ai_assistant/
│
├── app/                      # Backend Python Logic
│   ├── api/routes.py         # The API endpoints (upload, chat, sessions)
│   ├── core/config.py        # Configuration (Ollama URL, Default Model)
│   ├── models/chat.py        # Data structures for the API
│   └── services/
│       ├── memory_store.py   # SQLite integration (Chat History)
│       ├── rag_engine.py     # ChromaDB integration (PDF Engine)
│       ├── prompt_engine.py  # Persona handling
│       └── ollama_client.py  # Ollama streaming logic
│
├── frontend/                 # Frontend UI
│   ├── src/
│   │   ├── App.jsx           # The main React interface and logic
│   │   ├── App.css           # The Cyber-Glass styling
│   │   └── index.css         # Global styles
│   └── package.json          # Frontend dependencies
│
├── start_assistant.bat       # The One-Click Launch Script
└── architecture.png          # Visual Architecture Flowchart
```
