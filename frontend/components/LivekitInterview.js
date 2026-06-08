"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { Room, RoomEvent, ConnectionState } from "livekit-client";

export default function LivekitInterview({ questions, onTranscriptChange, roomSeed }) {
  const roomRef = useRef(null);
  const remoteAudioRef = useRef(null);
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

  const describeDisconnect = (reason) => {
    if (reason === undefined || reason === null) return "connection lost";
    return String(reason).replaceAll("_", " ").toLowerCase();
  };

  const getPromptQuestions = () =>
    (questions || [])
      .map((item) => (typeof item === "string" ? item : item?.question || JSON.stringify(item)))
      .map((item) => String(item).trim())
      .filter(Boolean);

  const clearRemoteAudio = () => {
    const container = remoteAudioRef.current;
    if (!container) return;
    container.replaceChildren();
  };

  const stopSession = async () => {
    if (roomRef.current) {
      await roomRef.current.disconnect();
      roomRef.current = null;
    }
    clearRemoteAudio();
    setStatus("ended");
  };

  useEffect(() => {
    return () => {
      if (roomRef.current) {
        roomRef.current.disconnect();
        roomRef.current = null;
      }
      clearRemoteAudio();
    };
  }, []);

  useEffect(() => {
    onTranscriptChange(transcript);
  }, [transcript, onTranscriptChange]);

  const startCall = async () => {
    setError("");
    setStatus("connecting");

    try {
      const promptQuestions = getPromptQuestions();
      const tokenResponse = await fetch("/token", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          room_name: roomName,
          questions: promptQuestions,
          instruction:
            "Conduct a concise professional mock interview. Ask only the supplied questions, one at a time, in order.",
        }),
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
      if (payload.agent_dispatch_error) {
        setError(`Agent dispatch warning: ${payload.agent_dispatch_error}`);
      }

      const room = new Room();
      roomRef.current = room;

      room.on(RoomEvent.ConnectionStateChanged, (state) => {
        if (state === ConnectionState.Connected) {
          setStatus("active");
          setError("");
        }
        if (state === ConnectionState.Reconnecting || state === ConnectionState.SignalReconnecting) {
          setStatus("reconnecting");
          setError("LiveKit connection interrupted. Reconnecting...");
        }
      });

      room.on(RoomEvent.Reconnecting, () => {
        setStatus("reconnecting");
        setError("LiveKit media connection interrupted. Reconnecting...");
      });

      room.on(RoomEvent.SignalReconnecting, () => {
        setStatus("reconnecting");
        setError("LiveKit signaling connection interrupted. Reconnecting...");
      });

      room.on(RoomEvent.Reconnected, () => {
        setStatus("active");
        setError("");
      });

      room.on(RoomEvent.Disconnected, (reason) => {
        clearRemoteAudio();
        setStatus("ended");
        if (reason !== undefined) {
          setError(`LiveKit disconnected: ${describeDisconnect(reason)}.`);
        }
      });

      room.on(RoomEvent.MediaDevicesError, (mediaError) => {
        setError(`Microphone error: ${mediaError?.message || "permission or device unavailable"}`);
      });

      room.on(RoomEvent.TrackSubscribed, (track) => {
        if (track.kind !== "audio") return;
        const element = track.attach();
        element.autoplay = true;
        element.dataset.livekitTrackSid = track.sid || "";
        remoteAudioRef.current?.appendChild(element);
      });

      room.on(RoomEvent.TrackUnsubscribed, (track) => {
        track.detach().forEach((element) => element.remove());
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

      await room.startAudio();
      await room.localParticipant.setMicrophoneEnabled(true);

      // Send interview context so the LiveKit agent can align with interview requirements.
      if (promptQuestions.length) {
        const encoder = new TextEncoder();
        const payloadBuffer = encoder.encode(
          JSON.stringify({
            type: "interview_context",
            questions: promptQuestions,
            instruction:
              "Conduct a concise professional mock interview. Ask only the supplied questions, one at a time, in order.",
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
      <div ref={remoteAudioRef} className="hidden" aria-hidden="true" />
      <textarea className="field min-h-32" value={transcript} readOnly />
    </div>
  );
}
