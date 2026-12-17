from fastapi import FastAPI
from contextlib import asynccontextmanager
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


session: ClientSession | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global session

    weather_server = Path(__file__).resolve().parent.parent / "weather" / "03_Weather.py"
    params = StdioServerParameters(command="uv", args=["run", str(weather_server)])

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as s:
            await s.initialize()
            session = s
            yield
            session = None


app = FastAPI(lifespan=lifespan)


@app.get("/tools")
async def list_tools():
    result = await session.list_tools()
    return [tool.name for tool in result.tools]


@app.post("/tools/{name}")
async def call_tool(name: str, arguments: dict):
    result = await session.call_tool(name, arguments=arguments)
    return {"result": result.content[0].text}