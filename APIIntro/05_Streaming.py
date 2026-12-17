from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from models import ChatRequest


app = FastAPI()


async def run_query_stream(query: str):
    yield f"Searching for: {query}\n"
    yield "This is a streaming response.\n"


@app.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    return StreamingResponse(
        run_query_stream(req.query),
        media_type="text/event-stream",
    )