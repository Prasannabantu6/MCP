import asyncio
import json
import os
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

server_params = StdioServerParameters(
    command="uv",
    args=[
        "run",
        str(Path(__file__).resolve().parent.parent / "weather" / "02_CoinGecko.py"),
    ],
)


async def query_mcp_server(query: str) -> str | None:
    print("Starting stdio client...")
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            print("Listing tools...")
            tools_result = await session.list_tools()
            print("Available tools:", tools_result)

            openai_tools = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.input_schema,
                    },
                }
                for tool in tools_result.tools
            ]

            messages = [{"role": "user", "content": query}]
            client = OpenAI(api_key=API_KEY)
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
                print(f"Calling MCP tool: {tool_call.function.name}")
                result = await session.call_tool(
                    tool_call.function.name,
                    arguments=json.loads(tool_call.function.arguments),
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result.content[0].text,
                    }
                )

            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=openai_tools,
                tool_choice="auto",
            )
            return response.choices[0].message.content


async def run() -> None:
    query = input("Ask a question: ").strip()
    if not query:
        raise ValueError("The query cannot be empty.")

    answer = await query_mcp_server(query)
    print("Assistant:", answer)


if __name__ == "__main__":
    asyncio.run(run())
