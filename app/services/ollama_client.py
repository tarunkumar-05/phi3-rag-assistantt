import httpx
import json
from typing import AsyncGenerator, Dict, Any, Optional
from app.core.config import get_settings
from app.models.chat import ChatRequest, CompletionRequest
from fastapi import HTTPException

settings = get_settings()

class OllamaClient:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.client = httpx.AsyncClient(timeout=300.0) # 5 minutes timeout for slow generations
    
    async def generate_chat(self, request: ChatRequest) -> Dict[str, Any]:
        """Non-streaming chat generation."""
        url = f"{self.base_url}/api/chat"
        payload = request.model_dump(exclude_none=True)
        if not payload.get("model"):
            payload["model"] = settings.DEFAULT_MODEL
        payload["stream"] = False
        
        try:
            response = await self.client.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"Ollama API error: {str(e)}")

    async def stream_chat(self, request: ChatRequest) -> AsyncGenerator[str, None]:
        """Streaming chat generation."""
        url = f"{self.base_url}/api/chat"
        payload = request.model_dump(exclude_none=True)
        if not payload.get("model"):
            payload["model"] = settings.DEFAULT_MODEL
        payload["stream"] = True

        try:
            async with self.client.stream("POST", url, json=payload) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line:
                        yield f"data: {line}\n\n"
        except httpx.HTTPError as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    async def generate_completion(self, request: CompletionRequest) -> Dict[str, Any]:
        """Non-streaming completion."""
        url = f"{self.base_url}/api/generate"
        payload = request.model_dump(exclude_none=True)
        if not payload.get("model"):
            payload["model"] = settings.DEFAULT_MODEL
        payload["stream"] = False
        
        try:
            response = await self.client.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"Ollama API error: {str(e)}")

    async def stream_completion(self, request: CompletionRequest) -> AsyncGenerator[str, None]:
        """Streaming completion."""
        url = f"{self.base_url}/api/generate"
        payload = request.model_dump(exclude_none=True)
        if not payload.get("model"):
            payload["model"] = settings.DEFAULT_MODEL
        payload["stream"] = True

        try:
            async with self.client.stream("POST", url, json=payload) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line:
                        yield f"data: {line}\n\n"
        except httpx.HTTPError as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
            
    async def get_tags(self) -> Dict[str, Any]:
        """Get available models from registry."""
        url = f"{self.base_url}/api/tags"
        try:
            response = await self.client.get(url)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"Ollama API error: {str(e)}")
