from typing import Dict, Any
from app.services.registry_service import load_prompt, REGISTRY_BASE
from datetime import datetime, timezone
import json
from pathlib import Path


def submit_prompt_for_review(team: str, name: str, version: str, prompt: str) -> Dict[str, Any]:
    """
    Submit a new prompt version for review (unapproved by default)
    """

    file_path = REGISTRY_BASE / team / f"{name}.json"

    # Load existing data
    prompt_data = load_prompt(team, name)

    # Check if version already exists
    for v in prompt_data["versions"]:
        if v["version"] == version:
            raise ValueError(f"Version {version} already exists")

    # Create new version entry
    new_version = {
        "version": version,
        "prompt": prompt,
        "approved": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "created_by": "mcp_user"
    }

    prompt_data["versions"].append(new_version)

    # Save back to JSON
    with open(file_path, "w") as f:
        json.dump(prompt_data, f, indent=2)

    return {
        "status": "submitted_for_review",
        "team": team,
        "name": name,
        "version": version,
        "approved": False
    }
