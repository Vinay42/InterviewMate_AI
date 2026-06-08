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
from livekit.plugins import silero

logger = logging.getLogger("interviewmate-agent")
logging.basicConfig(level=logging.INFO)


def _build_llm():
    if AGENT_CONFIG.llm_provider == "openai":
        from livekit.plugins.openai import LLM as OpenAILLM

        logger.info("Using OpenAI LLM: %s", AGENT_CONFIG.openai_model)
        return OpenAILLM(model=AGENT_CONFIG.openai_model)

    from livekit.plugins import sarvam

    logger.info("Using Sarvam LLM: %s", AGENT_CONFIG.sarvam_model)
    return sarvam.LLM(model=AGENT_CONFIG.sarvam_model)


def _build_stt():
    try:
        from livekit.plugins.openai import STT as OpenAISTT

        logger.info("Using OpenAI STT in English")
        return OpenAISTT(model="gpt-4o-mini-transcribe", language=AGENT_CONFIG.stt_language)
    except Exception:
        from livekit.plugins import sarvam

        logger.info("Using Sarvam STT in English")
        return sarvam.STT(language=AGENT_CONFIG.stt_language)


def _build_tts():
    try:
        from livekit.plugins.openai import TTS as OpenAITTS

        logger.info("Using OpenAI TTS in English")
        return OpenAITTS(model="gpt-4o-mini-tts", voice="alloy")
    except Exception:
        from livekit.plugins import sarvam

        logger.info("Using Sarvam TTS in English")
        return sarvam.TTS(
            target_language_code=AGENT_CONFIG.tts_language,
            speaker=AGENT_CONFIG.tts_voice,
        )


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
        self.session.generate_reply(instructions=GREETING_INSTRUCTIONS)

    async def on_exit(self) -> None:
        if self._bg_tasks:
            for task in list(self._bg_tasks):
                if not task.done():
                    task.cancel()
            await asyncio.gather(*list(self._bg_tasks), return_exceptions=True)

    async def apply_interview_context(self) -> None:
        if not self._interview_questions:
            return

        context_instruction = build_interview_context_instruction(
            self._interview_questions,
            self._interview_instruction,
        )

        existing_items = list(getattr(self._chat_ctx, "items", []) or [])
        if not existing_items:
            await self.update_chat_ctx(
                ChatContext([ChatMessage(role="system", text=SYSTEM_PROMPT), ChatMessage(role="system", text=context_instruction)])
            )
        else:
            new_items = [existing_items[0], ChatMessage(role="system", text=context_instruction)] + existing_items[1:]
            await self.update_chat_ctx(ChatContext(new_items))

        self.session.generate_reply(
            instructions=(
                "Start the mock interview now. Ask the first interview question only, in English."
            )
        )


def _extract_text_from_item(item: Any) -> str:
    text_parts: list[str] = []
    for c in getattr(item, "content", []) or []:
        t = getattr(c, "text", None)
        if t:
            text_parts.append(str(t))
    return " ".join(text_parts).strip()


async def entrypoint(ctx: JobContext) -> None:
    logger.info("Agent joined room: %s", ctx.room.name)

    agent = InterviewVoiceAgent()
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
    def _on_data_received(*args):
        try:
            payload = args[0] if len(args) > 0 else b""
            topic = args[3] if len(args) > 3 else None

            text = payload.decode("utf-8") if isinstance(payload, (bytes, bytearray)) else str(payload)
            data = json.loads(text)

            if topic == "interview_context" or data.get("type") == "interview_context":
                raw_questions = data.get("questions") or []
                questions = [str(q).strip() for q in raw_questions if str(q).strip()]

                if questions:
                    agent._interview_questions = questions
                    agent._interview_instruction = str(data.get("instruction", "")).strip()
                    agent.track_bg(agent.apply_interview_context())
                    logger.info("Loaded interview context with %d questions", len(questions))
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
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
