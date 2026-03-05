import asyncio
import json
import os
import sys
import httpx
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types
from gingr_client import GingrClient

# Read API key from environment variable
api_key = os.environ.get("GINGR_API_KEY")
app_code = os.environ.get("GINGR_APP_CODE")

if not api_key and not app_code:
    print("Error: GINGR_API_KEY and GINGR_APP_CODE environment variable is required", file=sys.stderr)
    sys.exit(1)

gingr = GingrClient(api_key, app_code)

# Create the MCP server instance
server = Server("gingr-mcp-server")

# ---- REGISTER TOOLS ----
@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_appointments",
            description="Get appointments from Gingr. Optionally filter by date or status.",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format"
                    },
                    "checked_in": {
                        "type": "boolean",
                        "description": "Filter by status: Only Checked In or All"
                    }
                }
            }
        ),

        types.Tool(
            name="reservations_by_owner",
            description="Get appointments of specific owner from Gingr using the Owner ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "owener_id": {
                        "type": "number",
                        "description": "Filter by status: Only Checked In or All"
                    }
                }
            }
        ),

        types.Tool(
            name="recently_cancelled_reservations",
            description="Get recently cancelled appointments from Gingr. Filter by date.",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format"
                    },
                }
            }
        ),

        types.Tool(
            name="list_invoices",
            description="Get POS transactions from Gingr.",
            inputSchema={
                "type": "object",
                "properties": {
                    "from_date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format"
                    },
                    "to_date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format"
                    }
                }
            }
        ),
    ]


# ---- HANDLE TOOL CALLS ----
@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    try:
        if name == "get_appointments":
            result = await gingr.get_appointments(
                start_date=arguments.get("start_date"),
                end_date=arguments.get("end_date"),
                checked_in=arguments.get("checked_in")
            )

        else:
            raise ValueError(f"Unknown tool: {name}")

        return [types.TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]

    except httpx.HTTPStatusError as e:
        return [types.TextContent(
            type="text",
            text=f"Gingr API error {e.response.status_code}: {e.response.text}"
        )]
    except Exception as e:
        return [types.TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )]
    
    
# ---- START THE SERVER ----
async def main():
    print("Gingr MCP server starting...", file=sys.stderr)
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())