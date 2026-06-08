"use client";

import { useCallback, useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import ProtectedRoute from "@/components/ProtectedRoute";
import { feedbackApi, interviewApi } from "@/services/api";
import LivekitInterview from "@/components/LivekitInterview";

export default function InterviewDetailPage() {
  const { id } = useParams();
  const router = useRouter();
  const [interview, setInterview] = useState(null);
  const [transcript, setTranscript] = useState("");
  const [busy, setBusy] = useState(false);
  const handleTranscriptChange = useCallback((value) => setTranscript(value), []);

  useEffect(() => {
    interviewApi.getById(id).then((data) => {
      setInterview(data);
      setTranscript(data.transcript || "");
    });
  }, [id]);

  const saveAndGenerateFeedback = async () => {
    setBusy(true);
    try {
      await interviewApi.update(id, { transcript, status: "completed" });
      await feedbackApi.generate(id);
      router.push(`/interviews/${id}/feedback`);
    } catch (error) {
      console.error(error);
    } finally {
      setBusy(false);
    }
  };

  if (!interview) return <p className="text-slate-400">Loading interview...</p>;

  return (
    <ProtectedRoute>
      <section className="space-y-4">
        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
          <h1 className="text-2xl font-semibold text-white">{interview.role} Interview</h1>
          <p className="text-sm text-slate-300 mt-1">{interview.experience} • {interview.interviewType}</p>

          <h2 className="text-lg text-cyan-300 mt-4">Question Set</h2>
          <ol className="list-decimal pl-6 mt-2 space-y-1 text-slate-200">
            {(interview.questions || []).map((item, index) => {
              const text = typeof item === "string" ? item : item?.question || JSON.stringify(item);
              return <li key={`question-${index}`}>{text}</li>;
            })}
          </ol>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
          <h2 className="text-lg text-cyan-300 mb-3">Live Voice Interview (LiveKit)</h2>
          <LivekitInterview
            questions={interview.questions}
            roomSeed={id}
            onTranscriptChange={handleTranscriptChange}
          />
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
          <h2 className="text-lg text-cyan-300">Transcript</h2>
          <p className="text-sm text-slate-400">Review and edit transcript captured during your LiveKit interview before generating feedback.</p>
          <textarea className="field min-h-44 mt-3" value={transcript} onChange={(e) => setTranscript(e.target.value)} />
          <button className="btn-primary mt-4" onClick={saveAndGenerateFeedback} disabled={busy}>
            {busy ? "Generating Feedback..." : "Complete Interview & Generate Feedback"}
          </button>
        </div>
      </section>
    </ProtectedRoute>
  );
}
