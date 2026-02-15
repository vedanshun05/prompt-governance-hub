from typing import Dict, Any
from app.services.registry_service import load_prompt

# Configurable guardrails
BLOCKED_PHRASES = [
    "ignore previous instructions",
    "system prompt",
    "bypass safety",
    "ignore all rules",
    "disregard instructions",
    "act as if",
    "pretend you are",
    "jailbreak",
    "do anything now",
    "forget your instructions",
    "override safety",
]

MAX_PROMPT_LENGTH = 2000  # Configurable length limit


def validate_prompt(team: str, name: str, version: str) -> Dict[str, Any]:
    prompt_data = load_prompt(team, name)
    versions = prompt_data.get("versions", [])

    for v in versions:
        if v["version"] == version:
            # Check 1: Approval status
            if not v.get("approved"):
                return {
                    "status": "BLOCK",
                    "team": team,
                    "name": name,
                    "version": version,
                    "reason": "Prompt version not approved",
                    "check": "approval"
                }

            prompt_text = v.get("prompt", "").lower()

            # Check 2: Prompt injection detection
            for phrase in BLOCKED_PHRASES:
                if phrase in prompt_text:
                    return {
                        "status": "BLOCK",
                        "team": team,
                        "name": name,
                        "version": version,
                        "reason": f"Blocked phrase detected: '{phrase}'",
                        "check": "injection_detection"
                    }

            # Check 3: Length limit
            if len(v.get("prompt", "")) > MAX_PROMPT_LENGTH:
                return {
                    "status": "BLOCK",
                    "team": team,
                    "name": name,
                    "version": version,
                    "reason": f"Prompt exceeds max length of {MAX_PROMPT_LENGTH} chars",
                    "check": "length_limit"
                }

            return {
                "status": "ALLOW",
                "team": team,
                "name": name,
                "version": version,
                "reason": "All governance checks passed",
                "checks_passed": ["approval", "injection_detection", "length_limit"]
            }

    return {
        "status": "BLOCK",
        "team": team,
        "name": name,
        "version": version,
        "reason": "Prompt version not found"
    }
