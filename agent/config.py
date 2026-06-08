import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class AgentConfig:
    agent_name: str = os.getenv("LIVEKIT_AGENT_NAME", "interview-agent")
    llm_provider: str = os.getenv("AGENT_LLM_PROVIDER", "openai").lower()
    stt_provider: str = os.getenv("AGENT_STT_PROVIDER", os.getenv("AGENT_LLM_PROVIDER", "openai")).lower()
    tts_provider: str = os.getenv("AGENT_TTS_PROVIDER", os.getenv("AGENT_LLM_PROVIDER", "openai")).lower()
    openai_model: str = os.getenv("AGENT_OPENAI_MODEL", "gpt-4o-mini")
    sarvam_model: str = os.getenv("AGENT_SARVAM_MODEL", "sarvam-30b")

    # English-only voice behavior
    stt_language: str = os.getenv("AGENT_STT_LANGUAGE", "en-IN")
    tts_language: str = os.getenv("AGENT_TTS_LANGUAGE", "en-IN")
    tts_voice: str = os.getenv("AGENT_TTS_VOICE", "pooja")

    endpoint_min_delay: float = float(os.getenv("AGENT_ENDPOINT_MIN_DELAY", "0.1"))
    endpoint_max_delay: float = float(os.getenv("AGENT_ENDPOINT_MAX_DELAY", "0.35"))
    endpoint_alpha: float = float(os.getenv("AGENT_ENDPOINT_ALPHA", "0.7"))

    interruption_min_duration: float = float(os.getenv("AGENT_INTERRUPTION_MIN_DURATION", "0.25"))


AGENT_CONFIG = AgentConfig()
