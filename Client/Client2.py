import asyncio
import json
import os
from contextlib import AsyncExitStack
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import OpenAI

from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = "gpt-4o-mini"

if not API_KEY:
    raise RuntimeError(
        "OPENAI_API_KEY is not set. Add it to Client/.env or your environment."
    )

SERVER_PATHS = [
    Path(__file__).resolve().parent.parent / "weather" / "02_CoinGecko.py",
    Path(__file__).resolve().parent.parent / "weather" / "03_Weather.py",
]


async def query_mcp_server(query: str) -> str | None:
    async with AsyncExitStack() as stack:
        sessions_by_tool = {}
        openai_tools = []

        for server_path in SERVER_PATHS:
            server_params = StdioServerParameters(
                command="uv",
                args=["run", str(server_path)],
            )
            print(f"Starting MCP server: {server_path.name}")
            read, write = await stack.enter_async_context(stdio_client(server_params))
            session = await stack.enter_async_context(ClientSession(read, write))
            await session.initialize()

            tools_result = await session.list_tools()
            for tool in tools_result.tools:
                if tool.name in sessions_by_tool:
                    raise ValueError(
                        f"Duplicate MCP tool name {tool.name!r}; "
                        "tool names must be unique across servers."
                    )

                sessions_by_tool[tool.name] = session
                openai_tools.append(
                    {
                        "type": "function",
                        "function": {
                            "name": tool.name,
                            "description": tool.description or "",
                            "parameters": tool.input_schema,
                        },
                    }
                )

        print("Available tools:", list(sessions_by_tool))
        messages = [{"role": "user", "content": query}]
        client = OpenAI(api_key=API_KEY)

        while True:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=openai_tools,
                tool_choice="auto",
            )
            assistant_message = response.choices[0].message
            messages.append(assistant_message)

            if not assistant_message.tool_calls:
                return assistant_message.content

            for tool_call in assistant_message.tool_calls:
                tool_name = tool_call.function.name
                print(f"Calling MCP tool: {tool_name}")
                session = sessions_by_tool.get(tool_name)
                if session is None:
                    raise ValueError(f"No MCP server provides tool {tool_name!r}.")

                result = await session.call_tool(
                    tool_name,
                    arguments=json.loads(tool_call.function.arguments),
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result.content[0].text,
                    }
                )


async def run() -> None:
    query = input("Ask a question: ").strip()
    if not query:
        raise ValueError("The query cannot be empty.")

    answer = await query_mcp_server(query)
    print("Assistant:", answer)


if __name__ == "__main__":
    asyncio.run(run())
