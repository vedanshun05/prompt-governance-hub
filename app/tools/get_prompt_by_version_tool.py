from typing import Dict, Any
from app.services.registry_service import load_prompt


def get_prompt_by_version(team: str, name: str, version: str) -> Dict[str, Any]:
    prompt_data = load_prompt(team, name)

    for v in prompt_data["versions"]:
        if v["version"] == version:
            if not v.get("approved"):
                raise ValueError(
                    f"Version {version} is not approved and cannot be used."
                )

            return {
                "team": team,
                "name": name,
                "version": v["version"],
                "prompt": v["prompt"],
                "approved": v["approved"],
            }

    raise ValueError(f"Version {version} not found for {team}/{name}")
