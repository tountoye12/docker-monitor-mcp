from mcp import ClientSession


async def handle_prompts(session: ClientSession) -> None:
    """
    Discover and retrieve available MCP prompts.
    """

    result = await session.list_prompts()

    available_prompts = {
        prompt.name: prompt
        for prompt in result.prompts
    }

    print("\nAvailable MCP prompts:")

    for prompt in available_prompts.values():
        print(f"- {prompt.name}: {prompt.description}")

    prompt_name = input(
        "\nEnter prompt name (or 'back'): "
    ).strip()

    if prompt_name.lower() == "back":
        return

    selected_prompt = available_prompts.get(prompt_name)

    if selected_prompt is None:
        print("Unknown prompt.")
        return

    arguments = {}

    for argument in selected_prompt.arguments or []:

        while True:

            label = argument.name

            if not argument.required:
                label += " [optional]"

            value = input(f"{label}: ").strip()

            if not value:
                if argument.required:
                    print("This argument is required.")
                    continue

                break

            arguments[argument.name] = value
            break

    result = await session.get_prompt(
        prompt_name,
        arguments=arguments
    )

    print("\nPrompt content:")
    print(result.model_dump_json(indent=2))