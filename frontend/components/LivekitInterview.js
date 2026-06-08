"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { Room, RoomEvent, ConnectionState } from "livekit-client";

export default function LivekitInterview({ questions, onTranscriptChange, roomSeed }) {
  const roomRef = useRef(null);
  const [status, setStatus] = useState("idle");
  const [transcript, setTranscript] = useState("");
  const [error, setError] = useState("");

  const roomName = useMemo(() => {
    if (roomSeed) return `interview-room-${roomSeed}`;
    if (!Array.isArray(questions) || questions.length === 0) return "interview-voice-room";
    return `interview-room-${questions.length}`;
  }, [questions, roomSeed]);

  const appendTranscript = (role, text) => {
    if (!text || !String(text).trim()) return;
    setTranscript((prev) => `${prev}\n${role}: ${String(text).trim()}`.trim());
  };

  const stopSession = async () => {
    if (roomRef.current) {
      await roomRef.current.disconnect();
      roomRef.current = null;
    }
    setStatus("ended");
  };

  useEffect(() => {
    return () => {
      if (roomRef.current) {
        roomRef.current.disconnect();
        roomRef.current = null;
      }
    };
  }, []);

  useEffect(() => {
    onTranscriptChange(transcript);
  }, [transcript, onTranscriptChange]);

  const startCall = async () => {
    setError("");
    setStatus("connecting");

    try {
      const tokenResponse = await fetch("/token", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ room_name: roomName }),
      });

      if (!tokenResponse.ok) {
        throw new Error(`Token endpoint failed (${tokenResponse.status})`);
      }

      const payload = await tokenResponse.json();
      const serverUrl = payload.server_url || payload.url;
      const participantToken = payload.participant_token || payload.token;

      if (!serverUrl || !participantToken) {
        throw new Error("Token response missing server_url/url or participant_token/token");
      }

      const room = new Room();
      roomRef.current = room;

      room.on(RoomEvent.ConnectionStateChanged, (state) => {
        if (state === ConnectionState.Connected) setStatus("active");
        if (state === ConnectionState.Disconnected) setStatus("ended");
      });

      room.on(RoomEvent.DataReceived, (data, participant) => {
        const text = new TextDecoder().decode(data);
        try {
          const parsed = JSON.parse(text);
          if (parsed?.transcript) {
            appendTranscript(participant?.identity || "agent", parsed.transcript);
          } else if (parsed?.text) {
            appendTranscript(participant?.identity || "agent", parsed.text);
          }
        } catch {
          appendTranscript(participant?.identity || "agent", text);
        }
      });

      await room.connect(serverUrl, participantToken);
      await room.localParticipant.setMicrophoneEnabled(true);

      // Send interview context so the LiveKit agent can align with interview requirements.
      const promptQuestions = (questions || []).map((item) =>
        typeof item === "string" ? item : item?.question || JSON.stringify(item)
      );
      if (promptQuestions.length) {
        const encoder = new TextEncoder();
        const payloadBuffer = encoder.encode(
          JSON.stringify({
            type: "interview_context",
            questions: promptQuestions,
            instruction:
              "Conduct a concise professional interview focused on these questions and return clear, role-based responses.",
          })
        );
        await room.localParticipant.publishData(payloadBuffer, { reliable: true, topic: "interview_context" });
      }
    } catch (err) {
      const message = err?.message || String(err);
      if (message.includes("fetch") || message.includes("Token endpoint")) {
        setError("Token server unreachable. Ensure backend is running and /token is reachable.");
      } else if (message.includes("401") || message.includes("403")) {
        setError("Token server rejected request. Check LIVEKIT keys in backend .env.");
      } else {
        setError(`Connection failed: ${message}`);
      }
      setStatus("idle");
    }
  };

  return (
    <div className="space-y-3">
      {!!error && <p className="text-sm text-rose-300">{error}</p>}
      <div className="flex items-center gap-3">
        <button className="btn-primary" onClick={startCall} disabled={status === "active" || status === "connecting"}>
          {status === "connecting" ? "Connecting..." : "Start Voice Interview"}
        </button>
        <button className="btn-secondary" onClick={stopSession}>
          End Call
        </button>
        <span className="text-xs text-slate-400">Status: {status}</span>
      </div>
      <textarea className="field min-h-32" value={transcript} readOnly />
    </div>
  );
}
