import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    PORT = int(os.getenv("PORT", "5000"))
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/interviewmate_ai")
    DB_NAME = os.getenv("DB_NAME", "interviewmate_ai")

    JWT_SECRET = os.getenv("JWT_SECRET", "dev_access_secret")
    JWT_REFRESH_SECRET = os.getenv("JWT_REFRESH_SECRET", "dev_refresh_secret")
    JWT_ACCESS_EXPIRES_MINUTES = int(os.getenv("JWT_ACCESS_EXPIRES_MINUTES", "30"))
    JWT_REFRESH_EXPIRES_DAYS = int(os.getenv("JWT_REFRESH_EXPIRES_DAYS", "7"))

    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
    LIVEKIT_URL = os.getenv("LIVEKIT_URL", "")
    LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY", "")
    LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET", "")
    LIVEKIT_AGENT_NAME = os.getenv("LIVEKIT_AGENT_NAME", "interview-agent")
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

    if FRONTEND_URL.strip() == "*":
        raise ValueError("FRONTEND_URL must be an explicit origin")
