import asyncio
import os
import sys

from copilot import CopilotClient, PermissionHandler, SubprocessConfig, define_native_tool


async def main() -> int:
    cli_path = os.environ.get("COPILOT_CLI_PATH", "").strip()
    if not cli_path:
        print("COPILOT_CLI_PATH must be set", file=sys.stderr)
        return 1

    model = os.environ.get("COPILOT_MODEL", "capi-dev-gpt-5.2")
    print(f"Using CLI from {cli_path}")
    print(f"Using model {model}")

    client = CopilotClient(
        SubprocessConfig(
            cli_path=cli_path,
            log_level="info",
        )
    )
    try:
        session = await client.create_session(
            {
                "model": model,
                "tools": [
                    define_native_tool(
                        "web_search",
                        properties={"external_web_access": False},
                    )
                ],
                "available_tools": ["web_search"],
                "on_permission_request": PermissionHandler.approve_all,
            }
        )

        response = await session.send_and_wait(
            {
                "prompt": (
                    "Using the web_search tool, answer this question about the GitHub Copilot SDK: "
                    "What class do you instantiate to connect to the Copilot CLI, "
                    "and what protocol does it use to communicate with the CLI server?"
                )
            },
            timeout=120,
        )

        content = getattr(getattr(response, "data", None), "content", None) if response else None
        if not content:
            print("No assistant response received", file=sys.stderr)
            return 1

        print()
        print(content)

        normalized = content.lower()
        if "copilotclient" not in normalized:
            print("Response did not mention CopilotClient", file=sys.stderr)
            return 1
        if "json-rpc" not in normalized and "stdio" not in normalized and "tcp" not in normalized:
            print("Response did not mention JSON-RPC/stdio/TCP", file=sys.stderr)
            return 1

        return 0
    finally:
        await client.force_stop()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
