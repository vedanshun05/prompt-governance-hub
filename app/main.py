from mcp.server.fastmcp import FastMCP
from app.tools.prompt_registry_tool import get_latest_prompt
from app.tools.validation_tool import validate_prompt
from app.tools.submit_prompt_tool import submit_prompt_for_review
from app.tools.prompt_history_tool import get_prompt_history
from app.tools.approve_prompt_tool import approve_prompt_version
from app.tools.get_prompt_by_version_tool import get_prompt_by_version
from app.tools.list_prompts_for_team_tool import list_prompts_for_team
from app.tools.validate_text_tool import validate_prompt_text


mcp = FastMCP("prompt-registry-mcp", host="0.0.0.0", port=8000)

@mcp.tool()
def get_prompt(team: str, name: str):
    """Fetch latest approved prompt for a team"""
    return get_latest_prompt(team, name)


@mcp.tool()
def validate_prompt_tool(team: str, name: str, version: str):
    """Validate if a prompt version passes all governance checks (approval, injection, length)"""
    return validate_prompt(team, name, version)

@mcp.tool()
def submit_prompt(team: str, name: str, version: str, prompt: str):
    """Submit a new prompt version for review"""
    return submit_prompt_for_review(team, name, version, prompt)

@mcp.tool()
def get_prompt_history_tool(team: str, name: str):
    """
    Get full version lineage for a prompt
    """
    return get_prompt_history(team, name)

@mcp.tool()
def approve_prompt(team: str, name: str, version: str):
    """Approve a prompt version"""
    return approve_prompt_version(team, name, version)


@mcp.tool()
def get_prompt_by_version_tool(team: str, name: str, version: str):
    """Fetch a specific approved prompt version"""
    return get_prompt_by_version(team, name, version)


@mcp.tool()
def list_prompts_for_team_tool(team: str):
    """List all prompts available for a team"""
    return list_prompts_for_team(team)


@mcp.tool()
def validate_text(prompt_text: str):
    """Validate raw prompt text against governance guardrails (injection detection + length limit). Use this to test any prompt before submitting."""
    return validate_prompt_text(prompt_text)


if __name__ == "__main__":
    import sys
    if "--sse" in sys.argv:
        mcp.run(transport="sse")
    else:
        mcp.run()
