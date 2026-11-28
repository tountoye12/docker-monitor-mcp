from mcp import ClientSession


async def list_resources(session: ClientSession) -> None:
    """
    Discover available static MCP resources.
    """

    result = await session.list_resources()

    print("\nAvailable MCP resources:")

    for resource in result.resources:
        print(f"\nName: {resource.name}")
        print(f"URI: {resource.uri}")
        print(f"Description: {resource.description}")
        print(f"MIME type: {resource.mimeType}")


async def list_resource_templates(session: ClientSession) -> None:
    """
    Discover available dynamic MCP resource templates.
    """

    result = await session.list_resource_templates()

    print("\nAvailable MCP resource templates:")

    for template in result.resourceTemplates:
        print(f"\nName: {template.name}")
        print(f"URI template: {template.uriTemplate}")
        print(f"Description: {template.description}")
        print(f"MIME type: {template.mimeType}")


async def read_resource(session: ClientSession) -> None:
    """
    Retrieve an MCP resource using its URI.
    """

    uri = input("\nEnter resource URI: ").strip()

    if not uri:
        print("Resource URI is required.")
        return

    result = await session.read_resource(uri)

    print("\nResource content:")
    print(result.model_dump_json(indent=2))