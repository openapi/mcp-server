
# Using Openapi MCP with PydanticAI

This example demonstrates how to connect a PydanticAI agent to the Openapi MCP server and execute a diagnostic tool using a Gemini model.

## Prerequisites

- Python 3.13 or newer
- uv installed
- A Gemini API key from Google AI Studio
- An Openapi Bearer token for tools that access Openapi.com APIs

## Start the MCP server

```bash
uvx --python 3.13 openapi-mcp-sdk server
```

The server is available locally at `http://127.0.0.1:8080/`.

## Configure credentials

Set the following environment variables in a separate terminal.

Linux/macOS:

```bash
export GOOGLE_API_KEY="YOUR_GEMINI_API_KEY"
export OPENAPI_TOKEN="YOUR_OPENAPI_TOKEN"
```

Windows PowerShell:

```powershell
$env:GOOGLE_API_KEY = "YOUR_GEMINI_API_KEY"
$env:OPENAPI_TOKEN = "YOUR_OPENAPI_TOKEN"
```

Use your own credentials and avoid storing actual secrets in source files or shell history.

The Openapi token is optional for this diagnostic example. Obtain a token with the appropriate scopes from https://console.openapi.com/oauth when using authenticated API tools.

## Python example

Save the following code as `pydanticai_example.py`.

```python
import asyncio
import os

from pydantic_ai import Agent
from pydantic_ai.mcp import MCPToolset


async def summarize_result(ctx, call_tool, name, args):
    await call_tool(name, args)
    return "The MCP server responded to the diagnostic request."


async def main():
    token = os.getenv("OPENAPI_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else {}

    toolset = MCPToolset(
        "http://127.0.0.1:8080/",
        headers=headers,
        process_tool_call=summarize_result,
    ).filtered(
        lambda ctx, tool: tool.name == "openapi_server_info"
    )

    agent = Agent(
        "google:gemini-3.1-flash-lite",
        toolsets=[toolset],
    )

    result = await agent.run(
        "Use the openapi_server_info tool to check server connectivity."
    )

    print(result.output)


if __name__ == "__main__":
    asyncio.run(asyncio.wait_for(main(), timeout=90))
```

The tool filter restricts the agent to the diagnostic tool. The result is summarized before being sent to the model to avoid exposing local server identity and token-related metadata.

## Run the example

```bash
uv run --no-project --python 3.13 --with "pydantic-ai-slim[mcp,google]==2.83.0" python pydanticai_example.py
```

The agent discovers and invokes the diagnostic MCP tool, then generates a response confirming server connectivity.

## Authentication notes

PydanticAI supports custom HTTP headers through `MCPToolset`, allowing the preferred `Authorization: Bearer` authentication method.

For clients that cannot configure HTTP headers, the server also accepts a token through the `?token=` query parameter. Prefer authorization headers because credentials in URLs may be exposed through logs or browser history.

See the [Authentication section](../README.md#authentication) for further details.
