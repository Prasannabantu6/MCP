
from mcp.server import MCPServer

# Create MCP server
mcp = MCPServer("weather")


# Register a function as an MCP tool
@mcp.tool()
def get_weather(location: str) -> str:
    """
    Gets the weather given a location

    Args:
        location: location, can be city, country, state, etc.
    """
    return "The weather is hot and dry"


# Start MCP server
if __name__ == "__main__":
    mcp.run()
