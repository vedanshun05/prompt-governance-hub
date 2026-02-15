from pathlib import Path
from typing import List, Dict, Any
import json

from app.services.registry_service import REGISTRY_BASE
from app.services.version_service import get_latest_approved_version


def list_prompts_for_team(team: str) -> List[Dict[str, Any]]:
    team_path = REGISTRY_BASE / team

    if not team_path.exists():
        raise FileNotFoundError(f"Team not found: {team}")

    prompts = []

    for file in team_path.glob("*.json"):
        with open(file, "r") as f:
            data = json.load(f)

        name = data.get("name")

        try:
            latest = get_latest_approved_version(data)
            prompts.append({
                "name": name,
                "latest_version": latest["version"],
                "approved": True
            })
        except ValueError:
            # No approved version yet
            prompts.append({
                "name": name,
                "latest_version": None,
                "approved": False
            })

    return prompts
