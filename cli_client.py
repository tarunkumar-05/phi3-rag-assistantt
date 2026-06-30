import httpx
import asyncio
import sys

API_BASE = "http://127.0.0.1:8000/api/v1"

async def chat_interactive():
    print("Welcome to Offline AI Assistant (Type 'exit' to quit)")
    print("-" * 50)
    
    messages = []
    
    async with httpx.AsyncClient(timeout=300.0) as client:
        while True:
            try:
                user_input = input("You: ")
                if user_input.lower() in ['exit', 'quit']:
                    break
                
                if not user_input.strip():
                    continue

                messages.append({"role": "user", "content": user_input})
                
                # Keep only the last 4 messages (2 turns) to keep context small and generation FAST
                recent_messages = messages[-4:]
                
                payload = {
                    "messages": recent_messages,
                    "stream": True
                }
                
                print("Assistant: ", end="", flush=True)
                
                full_response = ""
                # Use stream to read SSE
                async with client.stream("POST", f"{API_BASE}/chat", json=payload) as response:
                    if response.status_code != 200:
                        print(f"\n[Error: {response.status_code}] Make sure FastAPI and Ollama are running.")
                        messages.pop() # Remove failed message
                        continue
                        
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]
                            try:
                                import json
                                data_json = json.loads(data_str)
                                if "error" in data_json:
                                    print(f"\n[API Error]: {data_json['error']}")
                                    messages.pop()
                                    break
                                if "message" in data_json and "content" in data_json["message"]:
                                    chunk = data_json["message"]["content"]
                                    print(chunk, end="", flush=True)
                                    full_response += chunk
                            except json.JSONDecodeError:
                                pass
                
                print() # New line after response
                messages.append({"role": "assistant", "content": full_response})
                
            except httpx.ConnectError:
                print("\n[Error] Could not connect to API. Is FastAPI running on port 8000?")
                break
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"\n[Error] {str(e)}")
                break

if __name__ == "__main__":
    asyncio.run(chat_interactive())
