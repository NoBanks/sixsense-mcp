"""6sense MCP Server - Read-only tools for AI agents to interact with 6sense Revenue Intelligence."""

from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .client import SixsenseClient, SixsenseAPIError
from .schemas import (
    IdentifyVisitorInput,
    EnrichAccountInput,
    EnrichEmailInput,
    GetIntentScoreInput,
    ListBuyingStageAccountsInput,
    CheckSegmentMembershipInput,
    ListSegmentsInput,
    ListIntentTopicsInput,
)

APP_NAME = "sixsense-mcp"
VERSION = "0.1.0"

server = Server(APP_NAME)


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available MCP tools."""
    return [
        Tool(
            name="identify_visitor",
            description="Identify the company behind an anonymous website visitor by IP address. "
            "Returns firmographic information about the visitor's organization.",
            inputSchema={
                "type": "object",
                "properties": {
                    "ip_address": {
                        "type": "string",
                        "description": "The IP address to look up",
                        "minLength": 7,
                        "maxLength": 45,
                    }
                },
                "required": ["ip_address"],
                "additionalProperties": False,
            },
        ),
        Tool(
            name="enrich_account",
            description="Get detailed firmographics and technographics for a company by domain. "
            "Returns company size, industry, revenue, technology stack, and other firmographic data.",
            inputSchema={
                "type": "object",
                "properties": {
                    "domain": {
                        "type": "string",
                        "description": "The company domain (e.g., example.com)",
                        "minLength": 4,
                        "maxLength": 253,
                    }
                },
                "required": ["domain"],
                "additionalProperties": False,
            },
        ),
        Tool(
            name="enrich_email",
            description="Get detailed firmographics and technographics by email domain. "
            "Extracts the domain from the email and returns company enrichment data.",
            inputSchema={
                "type": "object",
                "properties": {
                    "email": {
                        "type": "string",
                        "description": "Email address to extract domain from for enrichment",
                        "minLength": 5,
                        "maxLength": 320,
                    }
                },
                "required": ["email"],
                "additionalProperties": False,
            },
        ),
        Tool(
            name="get_intent_score",
            description="Read the AI-driven intent score (0-100) for a target account. "
            "Higher scores indicate stronger buying intent signals.",
            inputSchema={
                "type": "object",
                "properties": {
                    "domain": {
                        "type": "string",
                        "description": "The company domain to get intent score for",
                        "minLength": 4,
                        "maxLength": 253,
                    }
                },
                "required": ["domain"],
                "additionalProperties": False,
            },
        ),
        Tool(
            name="list_buying_stage_accounts",
            description="Inventory accounts currently in a specific buying stage. "
            "Use to find accounts at different points in the buying journey.",
            inputSchema={
                "type": "object",
                "properties": {
                    "stage": {
                        "type": "string",
                        "description": "The buying stage to filter by",
                        "enum": ["awareness", "consideration", "decision", "purchase"],
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of accounts to return",
                        "default": 50,
                        "minimum": 1,
                        "maximum": 500,
                    },
                },
                "additionalProperties": False,
            },
        ),
        Tool(
            name="check_segment_membership",
            description="Check which marketing segments an account belongs to. "
            "Returns all segments the company is currently a member of.",
            inputSchema={
                "type": "object",
                "properties": {
                    "domain": {
                        "type": "string",
                        "description": "The company domain to check segment membership for",
                        "minLength": 4,
                        "maxLength": 253,
                    }
                },
                "required": ["domain"],
                "additionalProperties": False,
            },
        ),
        Tool(
            name="list_segments",
            description="Inventory marketing segments configured on the operator's 6sense account. "
            "Returns all available segments and their metadata.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of segments to return",
                        "default": 50,
                        "minimum": 1,
                        "maximum": 500,
                    },
                },
                "additionalProperties": False,
            },
        ),
        Tool(
            name="list_intent_topics",
            description="Inventory intent topics tracked by the operator's 6sense account. "
            "Returns all configured intent topics and their categories.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of intent topics to return",
                        "default": 50,
                        "minimum": 1,
                        "maximum": 500,
                    },
                },
                "additionalProperties": False,
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls for 6sense MCP server."""
    client = SixsenseClient()

    try:
        if name == "identify_visitor":
            input_data = IdentifyVisitorInput(**arguments)
            result = await client.identify_visitor(input_data.ip_address)
            return [TextContent(type="text", text=str(result))]

        elif name == "enrich_account":
            input_data = EnrichAccountInput(**arguments)
            result = await client.enrich_account(input_data.domain)
            return [TextContent(type="text", text=str(result))]

        elif name == "enrich_email":
            input_data = EnrichEmailInput(**arguments)
            result = await client.enrich_email(input_data.email)
            return [TextContent(type="text", text=str(result))]

        elif name == "get_intent_score":
            input_data = GetIntentScoreInput(**arguments)
            result = await client.get_intent_score(input_data.domain)
            return [TextContent(type="text", text=str(result))]

        elif name == "list_buying_stage_accounts":
            input_data = ListBuyingStageAccountsInput(**arguments)
            result = await client.list_buying_stage_accounts(
                stage=input_data.stage,
                limit=input_data.limit,
            )
            return [TextContent(type="text", text=str(result))]

        elif name == "check_segment_membership":
            input_data = CheckSegmentMembershipInput(**arguments)
            result = await client.check_segment_membership(input_data.domain)
            return [TextContent(type="text", text=str(result))]

        elif name == "list_segments":
            input_data = ListSegmentsInput(**arguments)
            result = await client.list_segments(limit=input_data.limit)
            return [TextContent(type="text", text=str(result))]

        elif name == "list_intent_topics":
            input_data = ListIntentTopicsInput(**arguments)
            result = await client.list_intent_topics(limit=input_data.limit)
            return [TextContent(type="text", text=str(result))]

        else:
            raise ValueError(f"Unknown tool: {name}")

    except SixsenseAPIError as e:
        return [TextContent(type="text", text=f"6sense API Error: {e.message} (status: {e.status_code})")]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {str(e)}")]


async def main():
    """Main entry point for the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


def main_sync() -> None:
    import asyncio
    asyncio.run(main())


if __name__ == "__main__":
    main_sync()
