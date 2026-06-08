from typing import Optional


def summarize_transcript_lines(lines: list[str]) -> Optional[str]:
    """Create a lightweight English summary from transcript lines.

    This helper is intentionally local-only so the agent can run without
    external summarization dependencies.
    """
    if not lines:
        return None

    cleaned = [line.strip() for line in lines if line and line.strip()]
    if not cleaned:
        return None

    head = cleaned[:3]
    tail = cleaned[-3:] if len(cleaned) > 3 else []

    parts = ["Interview summary:"]
    parts.extend(f"- {item}" for item in head)
    if tail:
        parts.append("- ...")
        parts.extend(f"- {item}" for item in tail)

    return "\n".join(parts)
