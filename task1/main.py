import json, os, time
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from .providers import ask_openai
from .common import todays_usage, validate_token_limit

app = FastAPI(title="Week 5 Task 1 – Streaming and Usage")

class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=10000)

@app.post("/chat/stream")
async def chat_stream(body: ChatRequest):
    try:
        validate_token_limit([{"role": "user", "content": body.prompt}])
    except ValueError as exc:
        raise HTTPException(status_code=413, detail=str(exc))
    async def events():
        # Real SDK streaming when configured; otherwise send a clearly labelled mock stream.
        if os.getenv("OPENAI_API_KEY"):
            from openai import AsyncOpenAI
            client = AsyncOpenAI()
            stream = await client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                messages=[{"role": "user", "content": body.prompt}], stream=True)
            async for chunk in stream:
                piece = chunk.choices[0].delta.content
                if piece:
                    yield f"data: {json.dumps({'text': piece})}\n\n"
        else:
            for word in ("[MOCK STREAM] " + body.prompt).split():
                yield f"data: {json.dumps({'text': word + ' '})}\n\n"
        yield "data: [DONE]\n\n"
    return StreamingResponse(events(), media_type="text/event-stream")

@app.get("/usage")
async def usage():
    return todays_usage()

@app.post("/chat")
async def chat(body: ChatRequest):
    try:
        return ask_openai(body.prompt)
    except ValueError as exc:
        raise HTTPException(status_code=413, detail=str(exc))
