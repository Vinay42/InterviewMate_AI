import asyncio
import json
import logging
from typing import Any

from dotenv import load_dotenv

from config import AGENT_CONFIG
from utils.prompts import (
    SYSTEM_PROMPT,
    GREETING_INSTRUCTIONS,
    build_interview_context_instruction,
)
from utils.tools import ask_for_clarification, repeat_question

load_dotenv()

from livekit.agents import JobContext, WorkerOptions, cli
from livekit.agents.llm import ChatContext, ChatMessage
from livekit.agents.voice import Agent, AgentSession
from livekit.agents.voice.turn import (
    EndpointingOptions,
    InterruptionOptions,
    PreemptiveGenerationOptions,
    TurnHandlingOptions,
)
from livekit.plugins import openai, sarvam, silero

logger = logging.getLogger("interviewmate-agent")
logging.basicConfig(level=logging.INFO)


def _build_llm():
    if AGENT_CONFIG.llm_provider == "openai":
        logger.info("Using OpenAI LLM: %s", AGENT_CONFIG.openai_model)
        return openai.LLM(model=AGENT_CONFIG.openai_model)

    if AGENT_CONFIG.llm_provider != "sarvam":
        raise ValueError(f"Unsupported AGENT_LLM_PROVIDER: {AGENT_CONFIG.llm_provider}")

    logger.info("Using Sarvam LLM: %s", AGENT_CONFIG.sarvam_model)
    return sarvam.LLM(model=AGENT_CONFIG.sarvam_model)


def _build_stt():
    if AGENT_CONFIG.stt_provider == "openai":
        logger.info("Using OpenAI STT in English")
        return openai.STT(model="gpt-4o-mini-transcribe", language=AGENT_CONFIG.stt_language)

    if AGENT_CONFIG.stt_provider == "sarvam":
        logger.info("Using Sarvam STT in English")
        return sarvam.STT(language=AGENT_CONFIG.stt_language)

    raise ValueError(f"Unsupported AGENT_STT_PROVIDER: {AGENT_CONFIG.stt_provider}")


def _build_tts():
    if AGENT_CONFIG.tts_provider == "openai":
        logger.info("Using OpenAI TTS in English")
        return openai.TTS(model="gpt-4o-mini-tts", voice="alloy")

    if AGENT_CONFIG.tts_provider == "sarvam":
        logger.info("Using Sarvam TTS in English")
        return sarvam.TTS(
            target_language_code=AGENT_CONFIG.tts_language,
            speaker=AGENT_CONFIG.tts_voice,
        )

    raise ValueError(f"Unsupported AGENT_TTS_PROVIDER: {AGENT_CONFIG.tts_provider}")


class InterviewVoiceAgent(Agent):
    def __init__(self) -> None:
        self._interview_questions: list[str] = []
        self._interview_instruction: str = ""
        self._bg_tasks: set[asyncio.Task] = set()

        super().__init__(
            instructions=SYSTEM_PROMPT,
            stt=_build_stt(),
            llm=_build_llm(),
            tts=_build_tts(),
            tools=[repeat_question, ask_for_clarification],
        )

    def track_bg(self, coro):
        task = asyncio.create_task(coro)
        self._bg_tasks.add(task)
        task.add_done_callback(self._bg_tasks.discard)
        return task

    async def on_enter(self) -> None:
        if self._interview_questions:
            self.session.generate_reply(
                instructions=(
                    "Start the mock interview now. Ask question 1 from the provided question set only, in English. "
                    "Do not ask a different or warm-up question."
                )
            )
            return

        self.session.generate_reply(instructions=GREETING_INSTRUCTIONS)

    async def on_exit(self) -> None:
        if self._bg_tasks:
            for task in list(self._bg_tasks):
                if not task.done():
                    task.cancel()
            await asyncio.gather(*list(self._bg_tasks), return_exceptions=True)

    async def apply_interview_context(self, *, start_interview: bool = True) -> None:
        if not self._interview_questions:
            return

        context_instruction = build_interview_context_instruction(
            self._interview_questions,
            self._interview_instruction,
        )

        existing_items = list(getattr(self._chat_ctx, "items", []) or [])
        if not existing_items:
            await self.update_chat_ctx(
                ChatContext(
                    [
                        ChatMessage(role="system", content=[SYSTEM_PROMPT]),
                        ChatMessage(role="system", content=[context_instruction]),
                    ]
                )
            )
        else:
            new_items = [existing_items[0], ChatMessage(role="system", content=[context_instruction])] + existing_items[1:]
            await self.update_chat_ctx(ChatContext(new_items))

        if start_interview:
            self.session.generate_reply(
                instructions=(
                    "Start or continue the mock interview using the provided question set only. "
                    "If no question from the set has been asked yet, ask question 1. Otherwise ask the next unanswered question. "
                    "Do not invent a new question."
                )
            )

    async def load_interview_context(self, data: dict[str, Any], *, start_interview: bool = True) -> bool:
        raw_questions = data.get("questions") or []
        questions = [str(q).strip() for q in raw_questions if str(q).strip()]

        if not questions:
            return False

        if questions == self._interview_questions:
            logger.info("Ignoring duplicate interview context with %d questions", len(questions))
            return True

        self._interview_questions = questions
        self._interview_instruction = str(data.get("instruction", "")).strip()
        await self.apply_interview_context(start_interview=start_interview)
        return True


def _extract_text_from_item(item: Any) -> str:
    text_parts: list[str] = []
    for c in getattr(item, "content", []) or []:
        if isinstance(c, str):
            text_parts.append(c)
            continue

        text = getattr(c, "text", None)
        if text:
            text_parts.append(str(text))
    return " ".join(text_parts).strip()


def _parse_interview_context_payload(raw_payload: Any) -> dict[str, Any] | None:
    if not raw_payload:
        return None

    try:
        data = json.loads(raw_payload if isinstance(raw_payload, str) else raw_payload.decode("utf-8"))
    except Exception:
        return None

    if data.get("type") != "interview_context":
        return None
    return data


async def entrypoint(ctx: JobContext) -> None:
    logger.info("Agent joined room: %s", ctx.room.name)

    agent = InterviewVoiceAgent()
    metadata_context = _parse_interview_context_payload(ctx.job.metadata)
    if metadata_context and await agent.load_interview_context(metadata_context, start_interview=False):
        logger.info("Loaded interview context from dispatch metadata with %d questions", len(agent._interview_questions))

    session = AgentSession(
        vad=silero.VAD.load(),
        turn_handling=TurnHandlingOptions(
            endpointing=EndpointingOptions(
                min_delay=AGENT_CONFIG.endpoint_min_delay,
                max_delay=AGENT_CONFIG.endpoint_max_delay,
                alpha=AGENT_CONFIG.endpoint_alpha,
            ),
            interruption=InterruptionOptions(
                enabled=True,
                min_duration=AGENT_CONFIG.interruption_min_duration,
            ),
            preemptive_generation=PreemptiveGenerationOptions(
                enabled=True,
                preemptive_tts=True,
            ),
        ),
    )

    @ctx.room.on("data_received")
    def _on_data_received(data_packet):
        try:
            payload = getattr(data_packet, "data", b"")
            topic = getattr(data_packet, "topic", None)

            text = payload.decode("utf-8") if isinstance(payload, (bytes, bytearray)) else str(payload)
            data = json.loads(text)

            if topic == "interview_context" or data.get("type") == "interview_context":
                async def _load_context():
                    if await agent.load_interview_context(data):
                        logger.info("Loaded interview context from data packet with %d questions", len(agent._interview_questions))

                agent.track_bg(_load_context())
        except Exception as e:
            logger.warning("Failed to parse data packet: %s", e)

    @session.on("user_input_transcribed")
    def _on_stt(ev):
        transcript = getattr(ev, "transcript", "")
        is_final = getattr(ev, "is_final", False)
        if transcript and is_final:
            agent.track_bg(
                ctx.room.local_participant.publish_data(
                    payload=json.dumps(
                        {
                            "type": "transcript",
                            "role": "user",
                            "text": transcript,
                            "transcript": transcript,
                            "language": "en-IN",
                        }
                    ),
                    reliable=True,
                )
            )

    @session.on("conversation_item_added")
    def _on_conversation_item(ev):
        item = getattr(ev, "item", None)
        if item and getattr(item, "role", None) == "assistant":
            text = _extract_text_from_item(item)
            if text:
                agent.track_bg(
                    ctx.room.local_participant.publish_data(
                        payload=json.dumps(
                            {
                                "type": "transcript",
                                "role": "agent",
                                "text": text,
                                "transcript": text,
                                "language": "en-IN",
                            }
                        ),
                        reliable=True,
                    )
                )

    await session.start(agent=agent, room=ctx.room)


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, agent_name=AGENT_CONFIG.agent_name))
