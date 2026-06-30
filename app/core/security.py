from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader
from app.core.config import get_settings
import os

settings = get_settings()

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# In a real app, this should be stored securely (e.g., hashed in a database or in .env)
# For this offline local setup, we might disable it by default or use a simple env var.
VALID_API_KEY = os.getenv("OFFLINE_AI_API_KEY", "dev-local-key")

async def get_api_key(api_key_header: str = Security(api_key_header)):
    # If no key is set in the environment, we might bypass auth for local dev
    if os.getenv("REQUIRE_AUTH", "false").lower() == "true":
        if api_key_header == VALID_API_KEY:
            return api_key_header
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Could not validate API KEY"
            )
    return None # Auth disabled
