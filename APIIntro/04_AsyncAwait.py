from fastapi import FastAPI

from models import ChatRequest, ChatResponse


app = FastAPI()


async def run_query(query: str, server: str) -> str:
    # Replace this placeholder with the async MCP client call.
    return f"{server}: {query}"


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    # await lets the server handle other requests
    # while this one waits on the MCP call
    answer = await run_query(req.query, req.server)
    return ChatResponse(answer=answer)