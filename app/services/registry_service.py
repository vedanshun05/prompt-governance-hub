import json
from pathlib import Path
# Path(__file__) is in app/services/
# .parent is app/
# .parent.parent is mcp-server/
REGISTRY_BASE = Path(__file__).resolve().parent.parent / "registry"


def load_prompt(team: str, name: str) -> dict:
    file_path = REGISTRY_BASE / team / f"{name}.json"

    if not file_path.exists():
        raise FileNotFoundError(f"Prompt not found: {team}/{name}")

    with open(file_path, "r") as f:
        return json.load(f)
