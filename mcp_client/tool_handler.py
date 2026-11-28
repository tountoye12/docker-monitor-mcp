from mcp import ClientSession

from mcp_client.arguments import collect_arguments


async def handle_tools(session: ClientSession) -> None:
    """
    Discover and execute available MCP tools.
    """

    tools = await session.list_tools()

    available_tools = {
        tool.name: tool
        for tool in tools.tools
    }

    print("\nAvailable MCP tools:")

    for tool in available_tools.values():
        print(f"- {tool.name}")

    tool_name = input(
        "\nEnter tool name (or 'back'): "
    ).strip()

    if tool_name.lower() == "back":
        return

    selected_tool = available_tools.get(tool_name)

    if selected_tool is None:
        print("Unknown tool.")
        return

    arguments = collect_arguments(
        selected_tool.inputSchema
    )

    result = await session.call_tool(
        tool_name,
        arguments=arguments
    )

    print("\nTool execution result:")
    print(result.model_dump_json(indent=2))