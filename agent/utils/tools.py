from typing import Annotated

from livekit.agents.llm import function_tool


@function_tool
async def repeat_question(question: Annotated[str, "Question text to repeat"]) -> str:
    """Repeat a question clearly for the candidate."""
    return f"Sure. Let me repeat the question: {question}"


@function_tool
async def ask_for_clarification(topic: Annotated[str, "Topic requiring clarification"]) -> str:
    """Prompt the candidate for a clearer or more specific answer."""
    return (
        f"Please clarify your answer on {topic}. "
        "Share a concrete example and your reasoning."
    )
