from typing import Dict, Any
from app.services.registry_service import load_prompt, REGISTRY_BASE
from datetime import datetime, timezone
import json


def approve_prompt_version(team: str, name: str, version: str) -> Dict[str, Any]:
    """
    Approve a specific prompt version
    """

    file_path = REGISTRY_BASE / team / f"{name}.json"

    prompt_data = load_prompt(team, name)

    version_found = False

    for v in prompt_data["versions"]:
        if v["version"] == version:
            v["approved"] = True
            v["approved_at"] = datetime.now(timezone.utc).isoformat()
            v["approved_by"] = "admin"
            version_found = True
        else:
            # Only one approved version at a time
            v["approved"] = False

    if not version_found:
        raise ValueError(f"Version {version} not found")

    # Save back to JSON
    with open(file_path, "w") as f:
        json.dump(prompt_data, f, indent=2)

    return {
        "status": "approved",
        "team": team,
        "name": name,
        "version": version,
        "approved": True
    }
