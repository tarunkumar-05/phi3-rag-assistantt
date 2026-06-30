from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from app.models.chat import ChatRequest, ChatResponse, CompletionRequest, CompletionResponse
from app.services.ollama_client import OllamaClient
from app.services.memory_store import memory_store
from app.services.prompt_engine import prompt_engine
from app.services.rag_engine import rag_engine
from typing import Dict, Any, List

router = APIRouter()

def get_ollama_client():
    return OllamaClient()

@router.post("/chat")
async def chat_endpoint(request: ChatRequest, client: OllamaClient = Depends(get_ollama_client)):
    # 1. Fetch History if session_id provided
    messages = request.messages
    if request.session_id:
        history = memory_store.get_history(request.session_id)
        # We append the new incoming messages to the retrieved history
        # (Assuming the client only sends the *new* messages if they are using sessions)
        messages = history + request.messages
        
    # 2. Extract latest user message for RAG query
    latest_user_msg = request.messages[-1].content if request.messages else ""
    
    # 3. Query RAG Engine for context
    context = rag_engine.query_context(latest_user_msg)
    
    # 4. Format prompt with Persona and Context
    # We will inject the system prompt as the first message
    system_content = prompt_engine.get_system_prompt(request.persona)
    if context:
        system_content += f"\n\nHere is some context from the user's documents to help answer:\n{context}"
        
    final_messages = [{"role": "system", "content": system_content}] + messages
    
    # Update request to pass to Ollama
    request.messages = final_messages
    
    # 5. Handle Streaming and Persistence
    if request.stream:
        # We must intercept the stream to save the final response to memory
        async def stream_and_save():
            full_response = ""
            async for chunk in client.stream_chat(request):
                yield chunk
                # Extract text from chunk if possible to build full response
                # Chunk format is "data: {...}\n\n"
                if chunk.startswith("data: "):
                    try:
                        import json
                        data = json.loads(chunk[6:])
                        if data.get("message", {}).get("content"):
                            full_response += data["message"]["content"]
                    except:
                        pass
            
            # Save to memory after stream finishes
            if request.session_id:
                # Save user's original message
                for msg in request.messages[-1:]: # The last one sent by client
                     memory_store.add_message(request.session_id, msg.role, msg.content)
                # Save assistant response
                memory_store.add_message(request.session_id, "assistant", full_response)
                
        return StreamingResponse(stream_and_save(), media_type="text/event-stream")
    else:
        response = await client.generate_chat(request)
        if request.session_id:
             for msg in request.messages[-1:]:
                 memory_store.add_message(request.session_id, msg.role, msg.content)
             memory_store.add_message(request.session_id, "assistant", response["message"]["content"])
        return response

@router.get("/sessions")
async def list_sessions():
    return {"sessions": memory_store.get_all_sessions()}

@router.get("/sessions/{session_id}")
async def get_session_history(session_id: str):
    return {"history": memory_store.get_history(session_id, limit=100)}

@router.get("/personas")
async def list_personas():
    return {"personas": list(prompt_engine.templates.keys())}

@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    content = await file.read()
    try:
        rag_engine.process_pdf(content, file.filename)
        return {"status": "success", "message": f"Processed {file.filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
