from mcp.server import MCPServer

mcp = MCPServer("Weather")

@mcp.tool()
def get_weather(location: str) -> str:
    """Gets the weather given a location"""
    return "warm and sunny"
