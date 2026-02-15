from typing import Dict, Any
from app.services.registry_service import load_prompt


def get_prompt_history(team: str, name: str) -> Dict[str, Any]:
    """
    Returns full version history for a given prompt.
    """

    prompt_data = load_prompt(team, name)

    versions = prompt_data.get("versions", [])

    history = []

    for v in versions:
        history.append({
            "version": v.get("version"),
            "approved": v.get("approved", False),
            "created_by": v.get("created_by", "unknown")
        })

    return {
        "team": team,
        "name": name,
        "total_versions": len(history),
        "history": history
    }