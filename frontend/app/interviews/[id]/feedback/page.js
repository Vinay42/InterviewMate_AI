"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import ProtectedRoute from "@/components/ProtectedRoute";
import { feedbackApi, interviewApi } from "@/services/api";
import { exportFeedbackPdf } from "@/utils/pdf";

export default function FeedbackPage() {
  const { id } = useParams();
  const [interview, setInterview] = useState(null);
  const [feedback, setFeedback] = useState(null);

  useEffect(() => {
    Promise.all([interviewApi.getById(id), feedbackApi.get(id)])
      .then(([i, f]) => {
        setInterview(i);
        setFeedback(f);
      })
      .catch(console.error);
  }, [id]);

  if (!interview || !feedback) return <p className="text-slate-400">Loading feedback...</p>;

  return (
    <ProtectedRoute>
      <section className="space-y-4">
        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
          <h1 className="text-2xl font-semibold text-white">{interview.role} Feedback</h1>
          <div className="grid md:grid-cols-4 gap-3 mt-4">
            {[
              ["Overall", feedback.overallScore],
              ["Technical", feedback.technicalScore],
              ["Communication", feedback.communicationScore],
              ["Confidence", feedback.confidenceScore],
            ].map(([label, value]) => (
              <div key={label} className="rounded-xl border border-slate-700 p-3">
                <p className="text-xs text-slate-400">{label}</p>
                <p className="text-2xl font-bold text-cyan-300">{value}</p>
              </div>
            ))}
          </div>

          <button className="btn-primary mt-5" onClick={() => exportFeedbackPdf(interview, feedback)}>
            Export Feedback as PDF
          </button>
        </div>

        <div className="grid md:grid-cols-3 gap-4">
          <div className="rounded-2xl border border-emerald-900 bg-slate-900 p-4">
            <h2 className="text-emerald-300 font-semibold mb-2">Strengths</h2>
            <ul className="text-sm space-y-1 text-slate-200 list-disc pl-5">
              {(feedback.strengths || []).map((item) => <li key={item}>{item}</li>)}
            </ul>
          </div>
          <div className="rounded-2xl border border-amber-900 bg-slate-900 p-4">
            <h2 className="text-amber-300 font-semibold mb-2">Weaknesses</h2>
            <ul className="text-sm space-y-1 text-slate-200 list-disc pl-5">
              {(feedback.weaknesses || []).map((item) => <li key={item}>{item}</li>)}
            </ul>
          </div>
          <div className="rounded-2xl border border-cyan-900 bg-slate-900 p-4">
            <h2 className="text-cyan-300 font-semibold mb-2">Suggestions</h2>
            <ul className="text-sm space-y-1 text-slate-200 list-disc pl-5">
              {(feedback.suggestions || []).map((item) => <li key={item}>{item}</li>)}
            </ul>
          </div>
        </div>
      </section>
    </ProtectedRoute>
  );
}
