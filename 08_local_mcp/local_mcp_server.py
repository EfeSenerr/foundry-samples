"""A real local stdio MCP server for demo 08. All port records are explicitly synthetic."""

import json

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

server = MCPServer("synthetic-port-operations", log_level="WARNING")
READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)


@server.tool(annotations=READ_ONLY)
def lookup_container(container_id: str) -> str:
    """Look up synthetic container DEMO1234567. This is not a real tracking system."""
    if container_id != "DEMO1234567":
        raise ValueError(f"Unknown synthetic container: {container_id}")
    return json.dumps(
        {
            "synthetic": True,
            "container_id": container_id,
            "status": "ready for pickup",
            "yard": "C4",
            "release_code": "DEMO-7429",
        }
    )


@server.tool(annotations=READ_ONLY)
def get_gate_hours() -> str:
    """Return synthetic truck gate opening hours."""
    return "SYNTHETIC DATA: Truck gate is open Monday-Friday, 06:00-22:00 UTC."


if __name__ == "__main__":
    server.run(transport="stdio")
