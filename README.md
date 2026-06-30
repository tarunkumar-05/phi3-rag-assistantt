# Offline AI Assistant

A fast, private, and local AI assistant built with FastAPI and Ollama. This architecture ensures zero external network calls, complying with strict data residency and air-gap requirements.

## Architecture Layers
1. **Client Layer**: CLI tool (included) or custom Web/Internal apps.
2. **FastAPI Gateway**: Handles streaming, health checks, and routing.
3. **Middleware**: Prompt Engine (templating), Memory Store (SQLite), Auth (API Keys).
4. **Ollama Runtime**: Local inference engine for models like Llama3, Mistral, or Phi-3.

## Prerequisites
1. **Python 3.10+**
2. **Ollama**: Installed and running locally. (Download from [ollama.com](https://ollama.com/))

## Setup Instructions

1. **Pull a Model in Ollama**
   Open your terminal and run:
   ```bash
   ollama pull llama3
   ```
   *(You can change the default model in `app/core/config.py`)*

2. **Install Python Dependencies**
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\Activate.ps1
   # On Linux/Mac:
   # source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Run the API Gateway**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

4. **Test with the CLI Client**
   Open a new terminal, activate the virtual environment, and run:
   ```bash
   python cli_client.py
   ```

## Endpoints
- `GET /health` : API Health status
- `GET /api/v1/models` : List downloaded Ollama models
- `POST /api/v1/chat` : Chat generation (supports streaming)
- `POST /api/v1/complete` : Text completion (supports streaming)
