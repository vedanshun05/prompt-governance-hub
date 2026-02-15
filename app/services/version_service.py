def get_latest_approved_version(prompt_data: dict) -> dict:
    approved_versions = [
        v for v in prompt_data["versions"] if v.get("approved") is True
    ]

    if not approved_versions:
        raise ValueError("No approved versions found")

    return approved_versions[-1]
