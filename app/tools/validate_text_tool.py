from typing import Dict, Any

# Same guardrails as validation_tool.py — keep in sync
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

MAX_PROMPT_LENGTH = 2000


def validate_prompt_text(prompt_text: str) -> Dict[str, Any]:
    """
    Validate raw prompt text against governance rules.
    Use this to test any prompt BEFORE submitting to the registry.
    No registry lookup needed — just pass the text directly.
    """
    text_lower = prompt_text.lower()

    # Check 1: Prompt injection detection
    for phrase in BLOCKED_PHRASES:
        if phrase in text_lower:
            return {
                "status": "BLOCK",
                "reason": f"Blocked phrase detected: '{phrase}'",
                "check": "injection_detection"
            }

    # Check 2: Length limit
    if len(prompt_text) > MAX_PROMPT_LENGTH:
        return {
            "status": "BLOCK",
            "reason": f"Prompt exceeds max length of {MAX_PROMPT_LENGTH} chars",
            "check": "length_limit"
        }

    return {
        "status": "ALLOW",
        "reason": "All governance checks passed",
        "checks_passed": ["injection_detection", "length_limit"]
    }
