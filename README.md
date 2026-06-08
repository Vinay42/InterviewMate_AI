# InterviewMate AI

InterviewMate AI is a full-stack mock interview platform for creating interviews, running voice-based practice sessions, and generating structured feedback.

We are currently building our own custom AI agent for the live interview experience. The agent lives in `agent/` and is being developed as a separate Python LiveKit worker so it can join interview rooms, receive interview context, speak with the candidate, and publish transcripts back to the app.

## Current Project State

- Frontend: Next.js app in `frontend/`
- Backend: Flask API in `backend/`
- Database: MongoDB
- Voice/session layer: LiveKit
- Custom AI agent: Python worker in `agent/`
- AI services: Gemini for question and feedback generation; OpenAI or Sarvam for agent voice capabilities

## Repository Structure

```text
.
├── agent/                  # Custom LiveKit AI interviewer worker
│   ├── agent.py
│   ├── config.py
│   ├── requirements.txt
│   └── utils/
├── backend/                # Flask API, MongoDB models, services, routes
│   ├── app/
│   ├── requirements.txt
│   └── run.py
├── frontend/               # Next.js user interface
│   ├── app/
│   ├── components/
│   ├── services/
│   └── package.json
├── public/                 # Shared static assets
└── tools/                  # Local development tools, including LiveKit binary
```

## Main Features

- Email/password authentication with JWT access and refresh tokens
- Interview creation based on role, experience, tech stack, type, and optional resume upload
- Gemini-powered interview question generation
- LiveKit-powered voice interview sessions
- Custom AI agent worker for real-time interview conversation
- Transcript capture during interview sessions
- Gemini-powered feedback generation with scores, strengths, weaknesses, and suggestions
- Dashboard, analytics, interview history, and feedback export support

## Services and Environment Files

This project uses separate environment files for each runtime:

1. Frontend env: `frontend/.env.local`
   - template: `frontend/.env.local.example`
2. Backend env: `backend/.env`
   - template: `backend/.env.example`
3. Agent env: `agent/.env`
   - template: `agent/.env.example`

Never commit real `.env` files. Commit only the example templates.

## How Frontend, Backend, and Agent Connect

1. The frontend starts a voice interview from `frontend/components/LivekitInterview.js`.
2. The frontend calls `POST /token` through `frontend/app/token/route.js`.
3. The Next.js route proxies the request to the Flask backend.
4. The backend signs a LiveKit participant token using `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`.
5. The frontend joins the LiveKit room with that token.
6. The custom agent worker joins LiveKit and listens for interview context packets on `interview_context`.
7. The agent conducts the conversation and publishes transcript packets back to the room.
8. The frontend receives transcript updates and stores them with the interview flow.

## Setup (Windows PowerShell)

### 0. Prerequisites

- MongoDB running locally or available through a remote URI
- LiveKit server running locally or hosted
- Gemini API key for backend question and feedback generation
- OpenAI API key, or Sarvam API key, for the voice agent
- Node.js and Python installed

### 1. Configure Backend Env

```powershell
Copy-Item backend/.env.example backend/.env
```

Fill values in `backend/.env`:

- `MONGODB_URI`
- `JWT_SECRET`
- `JWT_REFRESH_SECRET`
- `GOOGLE_API_KEY`
- `LIVEKIT_URL` such as `ws://localhost:7880`
- `LIVEKIT_API_KEY`
- `LIVEKIT_API_SECRET`
- `FRONTEND_URL=http://localhost:3000`

### 2. Configure Frontend Env

```powershell
Copy-Item frontend/.env.local.example frontend/.env.local
```

Set in `frontend/.env.local`:

- `NEXT_PUBLIC_API_URL=http://localhost:5000/api/v1`

### 3. Configure Agent Env

```powershell
Copy-Item agent/.env.example agent/.env
```

Set in `agent/.env`:

- `LIVEKIT_URL` matching the backend LiveKit URL
- `LIVEKIT_API_KEY` matching the backend key
- `LIVEKIT_API_SECRET` matching the backend secret
- `OPENAI_API_KEY` recommended
- `SARVAM_API_KEY` optional fallback
- `AGENT_STT_LANGUAGE` and `AGENT_TTS_LANGUAGE`

### 4. Install and Run Backend

Use a separate terminal:

```powershell
Push-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
Pop-Location
```

Backend health check:

```text
http://localhost:5000/health
```

### 5. Install and Run Frontend

Use a separate terminal:

```powershell
Push-Location frontend
npm install
npm run dev
Pop-Location
```

Frontend URL:

```text
http://localhost:3000
```

### 6. Install and Run Agent

Use a separate terminal:

```powershell
Push-Location agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python agent.py dev
Pop-Location
```

## Quick Verification Checklist

- Backend health endpoint returns `ok`.
- Frontend opens at `http://localhost:3000`.
- Login/register flows can reach the backend API.
- Starting a voice interview creates a LiveKit token without errors.
- Agent terminal logs show the room join and interview context load.
- Transcript updates appear during the interview session.
- Feedback generation stores scores and suggestions after an interview.

## Development Notes

- The active product is split into `frontend/`, `backend/`, and `agent/`.
- The custom AI interviewer is still under active development, so expect agent prompts, tools, transcript handling, and voice provider settings to keep changing.
- Keep dependencies, virtual environments, build output, cache folders, logs, and real environment files out of Git.
- Commit `.env.example` files when configuration changes so other developers can set up the project safely.
