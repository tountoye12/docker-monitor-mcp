import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from mcp_client.prompt_handler import handle_prompts

from config.settings import MCP_SERVER_URL
from mcp_client.tool_handler import handle_tools
from mcp_client.resource_handler import (
    list_resources,
    list_resource_templates,
    read_resource,
)


def display_menu() -> None:
    print("\n========== MCP CLIENT ==========")
    print("1. List and execute tools")
    print("2. List static resources")
    print("3. List resource templates")
    print("4. Read a resource")
    print("5. List and retrieve prompts")
    print("0. Exit")
    print("================================")


async def main():
    async with streamablehttp_client(MCP_SERVER_URL) as (read, write, _):
        async with ClientSession(read, write) as session:

            await session.initialize()

            print("\nConnected to MCP server.")

            handlers = {
                "1": handle_tools,
                "2": list_resources,
                "3": list_resource_templates,
                "4": read_resource,
                "5": handle_prompts,
            }

            while True:

                display_menu()

                choice = input("\nSelect an option: ").strip()

                if choice == "0":
                    print("Closing MCP session.")
                    break

                handler = handlers.get(choice)

                if handler is None:
                    print("Invalid option.")
                    continue

                try:
                    await handler(session)

                except (KeyboardInterrupt, EOFError):
                    raise

                except Exception as error:
                    print(f"Operation failed: {error}")


if __name__ == "__main__":
    try:
        asyncio.run(main())

    except (KeyboardInterrupt, EOFError):
        print("\nMCP client stopped.")