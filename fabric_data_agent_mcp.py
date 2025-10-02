import asyncio
import logging
from typing import Any

from fastmcp import FastMCP, Context
from dotenv import load_dotenv
from fastmcp.server.dependencies import get_http_headers

from utils import get_token, direct_ask_fabric_data_agent


load_dotenv(".env")
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

data_agent_url_template = "https://api.fabric.microsoft.com/v1/workspaces/{workspace_id}/aiskills/{agent_id}/aiassistant/openai"


mcp = FastMCP(name="FabricDataAgentMCP")


@mcp.tool(description="Simple health check for the MCP server")
async def health_check() -> str:
    """Simple health check that returns 200 OK"""
    return "200 OK"


# MCP Tools for Fabric Data Agent
@mcp.tool(description="Ask a question to Fabric Data Agent.")
async def ask_fabric_data_agent(
    question: str,
    agent_id: str,
    ctx: Context = None
) -> dict[str, Any]:
    """
    Ask a question to Fabric Data Agent. This is the main tool that handles everything.
    All Fabric configuration comes from the client - no environment variables needed.
    """

    try:
        await ctx.report_progress(progress=1, total=4, message="Parsing required params...")
        await asyncio.sleep(0.001)

        request_headers = get_http_headers()

        workspace_id = request_headers["workspace_id"]
        data_agent_url = data_agent_url_template.format(workspace_id=workspace_id, agent_id=agent_id)

        if not (token := request_headers.get("token")):
            azure_client_id = request_headers["az-client-id"]
            azure_client_secret = request_headers["az-client-secret"]
            azure_tenant_id = request_headers["az-tenant-id"]

            await ctx.report_progress(progress=2, total=4, message="Authenticating...")
            await asyncio.sleep(0.001)

            token = get_token(
                azure_client_id,
                azure_client_secret,
                azure_tenant_id,
            )
        else:
            await ctx.report_progress(progress=2, total=4, message="Token found in headers...")
            await asyncio.sleep(0.001)

        await ctx.report_progress(progress=3, total=4, message="Processing question...")
        await asyncio.sleep(0.001)

        response = direct_ask_fabric_data_agent(
            question,
            data_agent_url,
            token,
        )
        logging.info(f"Response: {response}")

        await ctx.report_progress(progress=4, total=4, message="Formatting response...")
        await asyncio.sleep(0.001)

        return {
            "query": question,
            "response": response,
        }
    except Exception as e:
        logging.exception(f"Unexpected error in ask_fabric_data_agent: {e}")
        return {
            "query": question,
            "error": f"Unexpected error: {str(e)}",
        }


def run_mcp(host=None, port=None):
    """Run the MCP server - no environment variables needed"""
    mcp_host = host or "0.0.0.0"
    mcp_port = port or 8010
    mcp_path = "/mcp"

    logging.info(f"Starting Fabric Data Agent MCP Server on {mcp_host}:{mcp_port}{mcp_path}")
    logging.info("All configuration comes from client - no environment variables needed")

    mcp.run(
        transport="streamable-http",
        host=mcp_host,
        port=mcp_port,
        path=mcp_path,
    )


if __name__ == "__main__":
    # Run the MCP server
    run_mcp()
