import os, secrets, uuid
from typing import Dict, List
from fastapi import FastAPI, Depends, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

class Settings:
    def __init__(self):
        self.api_key = os.getenv("APP_API_KEY", "change-this-demo-key")
        self.origins = ["http://localhost:3000", "http://127.0.0.1:3000"]

class ChatInput(BaseModel):
    message: str = Field(min_length=1, max_length=10000)

class SessionStore:
    def __init__(self):
        self.data: Dict[str, list] = {}

class MockLLM:
    async def reply(self, messages):
        return "Mock assistant: " + messages[-1]["content"]

def get_settings():
    return Settings()

def get_store():
    return store

def get_llm():
    return llm

settings, store, llm = Settings(), SessionStore(), MockLLM()
app = FastAPI(title="Week 5 Task 4 – Secured Chat API")
app.add_middleware(CORSMiddleware, allow_origins=settings.origins,
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

async def require_api_key(x_api_key: str | None = Header(default=None),
                          config: Settings = Depends(get_settings)):
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="Missing API key")
    if not secrets.compare_digest(x_api_key, config.api_key):
        raise HTTPException(status_code=403, detail="Invalid API key")
    return True

@app.exception_handler(HTTPException)
async def http_error_handler(request, exc):
    return JSONResponse(status_code=exc.status_code,
                        content={"error": {"status": exc.status_code, "message": str(exc.detail)}})

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    return JSONResponse(status_code=422,
                        content={"error": {"status": 422, "message": "Request validation failed",
                                           "details": exc.errors()}})

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/sessions", dependencies=[Depends(require_api_key)])
async def create_session(db: SessionStore = Depends(get_store)):
    session_id = str(uuid.uuid4())
    db.data[session_id] = []
    return {"session_id": session_id}

@app.post("/sessions/{session_id}/chat", dependencies=[Depends(require_api_key)])
async def chat(session_id: str, body: ChatInput,
               db: SessionStore = Depends(get_store), client: MockLLM = Depends(get_llm)):
    if len(body.message) > 2000:
        raise HTTPException(status_code=413, detail="Message too long")
    if session_id not in db.data:
        raise HTTPException(status_code=404, detail="Session not found")
    db.data[session_id].append({"role": "user", "content": body.message})
    try:
        answer = await client.reply(db.data[session_id])
    except Exception:
        raise HTTPException(status_code=502, detail="LLM provider failed")
    db.data[session_id].append({"role": "assistant", "content": answer})
    return {"session_id": session_id, "reply": answer}

@app.get("/sessions/{session_id}/messages", dependencies=[Depends(require_api_key)])
async def messages(session_id: str, db: SessionStore = Depends(get_store)):
    if session_id not in db.data:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"session_id": session_id, "messages": db.data[session_id]}
