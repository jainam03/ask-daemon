from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from agent import stream_reply, reset_memory

app = FastAPI()

@app.get("/ask")
def ask_endpoint(prompt: str, cwd: str = ""):
    return StreamingResponse(
        stream_reply(prompt, cwd=cwd or None),
        media_type="text/plain; charset=utf-8",
    )

@app.post("/reset")
def reset_endpoint():
    reset_memory()
    return {"status": "Memory cleared."}