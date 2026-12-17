from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
import asyncio
import traceback


server_params = StdioServerParameters(
    command="uv",
    args=[
        "run", 
        "C:\\Users\\vbhar\\Desktop\\MINA clg sessions\\Module-6\\MCP\\weather\\02_CoinGecko.py"
        ],
)


async def run():
    try:
        print("Starting stdio client...")
        async with stdio_client(server_params) as (read, write):
            print("Client connected, creating session...")
            async with ClientSession(read, write) as session:
                print("Initializing session...")
                await session.initialize()

                print("Listing tools...")
                tools = await session.list_tools()
                print("Available tools:", tools)

                print("Calling CoinGecko tool...")
                result = await session.call_tool(
                    "get_cryptocurrency_price",
                    arguments={"crypto": "bitcoin"},
                )
                print("Tool result:", result)
    except Exception:
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(run())