#!/usr/bin/env python3
"""
SSE-based MCP Server for Archestra compatibility.
Implements /sse endpoint for server-to-client streaming and /messages for client-to-server requests.
"""
import json
import asyncio
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Any, Dict, AsyncGenerator

# Import all tool functions
from app.tools.prompt_registry_tool import get_latest_prompt
from app.tools.validation_tool import validate_prompt
from app.tools.submit_prompt_tool import submit_prompt_for_review
from app.tools.prompt_history_tool import get_prompt_history
from app.tools.approve_prompt_tool import approve_prompt_version
from app.tools.get_prompt_by_version_tool import get_prompt_by_version
from app.tools.list_prompts_for_team_tool import list_prompts_for_team
from app.tools.validate_text_tool import validate_prompt_text

app = FastAPI(title="Prompt Governance MCP Server")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tool registry
TOOLS = {
    "get_prompt": {
        "function": get_latest_prompt,
        "description": "Get the latest approved prompt for a team and name",
        "parameters": ["team", "name"]
    },
    "validate_prompt_tool": {
        "function": validate_prompt,
        "description": "Validate a prompt version (checks approval status, injection patterns, length)",
        "parameters": ["team", "name", "version"]
    },
    "submit_prompt": {
        "function": submit_prompt_for_review,
        "description": "Submit a new prompt version for review",
        "parameters": ["team", "name", "version", "prompt"]
    },
    "get_prompt_history_tool": {
        "function": get_prompt_history,
        "description": "Get the full version history for a prompt",
        "parameters": ["team", "name"]
    },
    "approve_prompt": {
        "function": approve_prompt_version,
        "description": "Approve a specific prompt version (team leads only)",
        "parameters": ["team", "name", "version"]
    },
    "get_prompt_by_version_tool": {
        "function": get_prompt_by_version,
        "description": "Get a specific prompt version (must be approved)",
        "parameters": ["team", "name", "version"]
    },
    "list_prompts_for_team_tool": {
        "function": list_prompts_for_team,
        "description": "List all available prompts for a team",
        "parameters": ["team"]
    },
    "validate_text": {
        "function": validate_prompt_text,
        "description": "Validate raw prompt text for injection patterns and length before submission",
        "parameters": ["text"]
    }
}

def format_sse_message(data: dict) -> str:
    """Format a message as SSE event"""
    return f"data: {json.dumps(data)}\n\n"

async def sse_generator() -> AsyncGenerator[str, None]:
    """SSE event stream that sends MCP protocol messages"""
    # Send endpoint information on connection
    endpoint_msg = {
        "endpoint": "/sse"
    }
    yield format_sse_message(endpoint_msg)
    
    # Keep connection alive
    while True:
        await asyncio.sleep(30)  # Send keepalive every 30 seconds
        yield ": keepalive\n\n"

@app.get("/")
async def root():
    """Health check"""
    return {"status": "ok", "server": "Prompt Governance MCP", "version": "1.0.0"}

@app.post("/")
async def root_mcp_endpoint(request: Request):
    """MCP protocol endpoint at root (same as /messages) - Archestra uses this"""
    return await messages_endpoint(request)

@app.get("/sse")
async def sse_endpoint():
    """SSE endpoint for MCP protocol (server-to-client streaming)"""
    return StreamingResponse(
        sse_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

@app.post("/messages")
async def messages_endpoint(request: Request):
    """Messages endpoint for MCP protocol (client-to-server requests)"""
    try:
        body = await request.json()
        method = body.get("method")
        params = body.get("params", {})
        
        # Handle MCP protocol methods
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": body.get("id"),
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {
                        "tools": {}
                    },
                    "serverInfo": {
                        "name": "prompt-registry-mcp",
                        "version": "1.0.0"
                    }
                }
            }
        
        elif method == "tools/list":
            tools = []
            for name, info in TOOLS.items():
                tools.append({
                    "name": name,
                    "description": info["description"],
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            param: {"type": "string"} for param in info["parameters"]
                        },
                        "required": info["parameters"]
                    }
                })
            return {
                "jsonrpc": "2.0",
                "id": body.get("id"),
                "result": {
                    "tools": tools
                }
            }
        
        elif method == "tools/call":
            tool_name = params.get("name")
            tool_args = params.get("arguments", {})
            
            if tool_name not in TOOLS:
                return {
                    "jsonrpc": "2.0",
                    "id": body.get("id"),
                    "error": {
                        "code": -32601,
                        "message": f"Tool {tool_name} not found"
                    }
                }
            
            try:
                tool_info = TOOLS[tool_name]
                result = tool_info["function"](**tool_args)
                
                return {
                    "jsonrpc": "2.0",
                    "id": body.get("id"),
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps(result, indent=2)
                            }
                        ]
                    }
                }
            except Exception as e:
                return {
                    "jsonrpc": "2.0",
                    "id": body.get("id"),
                    "error": {
                        "code": -32603,
                        "message": str(e)
                    }
                }
        
        else:
            return {
                "jsonrpc": "2.0",
                "id": body.get("id"),
                "error": {
                    "code": -32601,
                    "message": f"Method {method} not found"
                }
            }
    
    except Exception as e:
        return {
            "jsonrpc": "2.0",
            "error": {
                "code": -32700,
                "message": f"Parse error: {str(e)}"
            }
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
