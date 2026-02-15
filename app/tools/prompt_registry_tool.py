from typing import Dict, Any
from app.services.registry_service import load_prompt
from app.services.version_service import get_latest_approved_version

def get_latest_prompt(team: str, name: str) -> Dict[str, Any]:
    prompt_data = load_prompt(team, name)
    latest = get_latest_approved_version(prompt_data)

    return {
        "team": team,
        "name": name,
        "version": latest["version"],
        "prompt": latest["prompt"],
        "approved": latest["approved"]
    }
