# Fabric Data Agent MCP Server

A Model Context Protocol (MCP) server that provides tools to interact with Microsoft Fabric's Data Agent. This server enables seamless integration with Fabric's AI capabilities through a standardized protocol.

## Overview

The Fabric Data Agent MCP Server exposes Microsoft Fabric Data Agent functionality through the MCP protocol, allowing AI assistants and other clients to query and interact with Fabric workspaces using natural language.

## Features

- **MCP Protocol Support**: Full implementation of the Model Context Protocol for standardized AI tool integration
- **Fabric Data Agent Integration**: Direct access to Microsoft Fabric's Data Agent capabilities
- **Flexible Authentication**: Supports pre-generated Bearer token (default) and Azure Service Principal authentication
- **Docker Support**: Containerized deployment with Docker and Docker Compose
- **Health Monitoring**: Built-in health check endpoint for service monitoring

## Available Tools

### 1. `health_check`
Simple health check that returns server status.

**Returns**: `"200 OK"`

### 2. `ask_fabric_data_agent`
Ask questions to the Fabric Data Agent in a specific workspace.

**Returns**: String response from the Fabric Data Agent

## API Parameters & Headers

All configuration is passed via HTTP headers and tool parameters. No environment variables needed on the server side.

### Tool Parameters

When calling `ask_fabric_data_agent`:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `question` | string | Yes | The question to ask the data agent |
| `agent_id` | string | Yes | The Fabric Data Agent ID |

### HTTP Headers

#### Default: Using Pre-generated Token (Recommended)

```
workspace_id: <your-fabric-workspace-id>
token: <your-bearer-token>
```

| Header | Required | Description |
|--------|----------|-------------|
| `workspace_id` | Yes | Your Microsoft Fabric workspace ID |
| `token` | Yes | Pre-generated Bearer token for Fabric API access |

#### Alternative: Using Azure Service Principal

```
workspace_id: <your-fabric-workspace-id>
az-client-id: <azure-client-id>
az-client-secret: <azure-client-secret>
az-tenant-id: <azure-tenant-id>
```

| Header | Required | Description |
|--------|----------|-------------|
| `workspace_id` | Yes | Your Microsoft Fabric workspace ID |
| `az-client-id` | Yes | Azure Service Principal client ID |
| `az-client-secret` | Yes | Azure Service Principal client secret |
| `az-tenant-id` | Yes | Azure tenant ID |


## Requirements

- Python 3.12 or higher
- Microsoft Fabric workspace with Data Agent enabled
- Pre-generated Bearer token OR Azure Service Principal with Fabric access
- Required Python packages (see `requirements.txt`)

## Installation

### Local Setup

1. **Clone the repository**:
```bash
git clone <repository-url>
cd fabric_data_agent_mcp
```

2. **Create a virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Create `.env` file** (optional):
```bash
MCP_HOST=0.0.0.0
MCP_PORT=8010
```

### Docker Setup

1. **Build the Docker image**:
```bash
docker build -t fda_mcp .
```

2. **Run with Docker Compose**:
```bash
docker-compose up -d
```

## Usage

### Running Locally

**Option 1: Using the run script**:
```bash
python run_mcp.py
```

**Option 2: Direct execution**:
```bash
python fabric_data_agent_mcp.py
```

The server will start on `http://0.0.0.0:8010/mcp` by default.

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MCP_HOST` | Server host address | `0.0.0.0` |
| `MCP_PORT` | Server port | `8010` |

### Server Configuration

The server uses the following defaults:
- **Transport**: `streamable-http`
- **Path**: `/mcp`
- **Host**: `0.0.0.0` (accepts connections from any network interface)
- **Port**: `8010`

## Architecture

```
┌─────────────────┐
│  MCP Client     │
│  (AI Assistant) │
└────────┬────────┘
         │
         │ HTTP/MCP Protocol
         │
┌────────▼────────────────────┐
│  FastMCP Server             │
│  - health_check             │
│  - ask_fabric_data_agent    │
└────────┬────────────────────┘
         │
         │ Authentication
         │
┌────────▼────────────────────┐
│  Azure MSAL                 │
│  (Token Management)         │
└────────┬────────────────────┘
         │
         │ Bearer Token
         │
┌────────▼────────────────────┐
│  Microsoft Fabric           │
│  Data Agent API             │
└─────────────────────────────┘
```

## API Endpoint

The server exposes the MCP endpoint at:
```
http://<host>:<port>/mcp
```

Default: `http://localhost:8010/mcp`

## Example Usage

### Using with MCP Client (Token Authentication)

```python
import requests

# Call the ask_fabric_data_agent tool with token authentication
response = requests.post(
    "http://localhost:8010/mcp",
    headers={
        "workspace_id": "your-workspace-id",
        "token": "your-bearer-token"
    },
    json={
        "tool": "ask_fabric_data_agent",
        "parameters": {
            "question": "What data is available in my workspace?",
            "agent_id": "your-agent-id"
        }
    }
)

print(response.json())
```

### Alternative: Using with Azure Service Principal

```python
import requests

# Call the ask_fabric_data_agent tool with Service Principal authentication
response = requests.post(
    "http://localhost:8010/mcp",
    headers={
        "workspace_id": "your-workspace-id",
        "az-client-id": "your-client-id",
        "az-client-secret": "your-client-secret",
        "az-tenant-id": "your-tenant-id"
    },
    json={
        "tool": "ask_fabric_data_agent",
        "parameters": {
            "question": "What data is available in my workspace?",
            "agent_id": "your-agent-id"
        }
    }
)

print(response.json())
```

## Development

### Adding New Tools

To add a new tool, use the `@mcp.tool()` decorator:

```python
@mcp.tool(description="Description of your tool")
async def your_tool_name(param1: str, param2: int, ctx: Context) -> str:
    """
    Detailed description of what your tool does.
    """
    # Your implementation here
    return "result"
```

### Logging

The server uses Python's standard logging module. Logs include:
- Authentication events
- API calls and responses
- Error details
- Progress updates

## Troubleshooting

### Common Issues

**Server won't start**:
- Check if port 8010 is already in use
- Verify Python version (3.12+ required)
- Ensure all dependencies are installed

**Authentication errors**:
- Verify your Bearer token is valid and hasn't expired
- Check that the token has appropriate Fabric workspace access
- If using Service Principal: verify Azure credentials are correct and Service Principal has Fabric access

**Timeout errors**:
- Default timeout is 120 seconds
- Large queries may take longer
- Check network connectivity to Fabric API

**Docker issues**:
- Ensure Docker daemon is running
- Check port mapping in `docker-compose.yml`
- View logs: `docker-compose logs -f`

## Security Considerations

- Never commit credentials to version control
- Use environment variables or secure vaults for secrets
- Rotate Service Principal credentials regularly
- Implement rate limiting for public endpoints
- Restrict network access using firewalls

## Support

For issues and questions:
- Create an issue in the repository
- Contact your Fabric workspace administrator
- Refer to [Microsoft Fabric documentation](https://learn.microsoft.com/en-us/fabric/)

## Acknowledgments

Built with:
- [FastMCP](https://github.com/jlowin/fastmcp) - MCP server framework
- [MSAL Python](https://github.com/AzureAD/microsoft-authentication-library-for-python) - Azure authentication
- [OpenAI Python SDK](https://github.com/openai/openai-python) - API client
- [Microsoft Fabric](https://www.microsoft.com/en-us/microsoft-fabric) - Data platform

