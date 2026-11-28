import logging
from mcp.server.fastmcp import FastMCP
from mcp_server.tools import register_tools
from config.settings import MCP_HOST, MCP_PORT, LOG_LEVEL
from mcp_server.resources import register_resources
from mcp_client.prompt_handler import register_prompts

logging.basicConfig(level=LOG_LEVEL)
logger = logging.getLogger(__name__)

mcp = FastMCP(
    "Docker Monitor",
    host=MCP_HOST,
    port=MCP_PORT
)

register_tools(mcp)
register_resources(mcp)
register_prompts(mcp)

if __name__ == "__main__":
    logger.info("Docker Monitor MCP is starting...")
    mcp.run(transport="streamable-http")