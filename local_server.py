from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from agent import stream_reply, reset_memory
from formatter import format_stream

app = FastAPI()


@app.get("/ask")
def ask_endpoint(prompt: str, cwd: str = "", plain: bool = False):
    stream = stream_reply(prompt, cwd=cwd or None)
    if not plain:
        stream = format_stream(stream)
    return StreamingResponse(
        stream,
        media_type="text/plain; charset=utf-8",
    )


@app.post("/reset")
def reset_endpoint():
    reset_memory()
    return {"status": "Memory cleared."}