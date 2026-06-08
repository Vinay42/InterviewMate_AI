"use client";

import { useEffect, useState } from "react";
import ProtectedRoute from "@/components/ProtectedRoute";
import TrendBars from "@/components/TrendBars";
import { interviewApi, userApi } from "@/services/api";

export default function AnalyticsPage() {
  const [analytics, setAnalytics] = useState(null);
  const [category, setCategory] = useState("");
  const [interviews, setInterviews] = useState([]);

  useEffect(() => {
    userApi.analytics().then(setAnalytics).catch(console.error);
  }, []);

  useEffect(() => {
    const query = new URLSearchParams();
    if (category) query.set("category", category);
    interviewApi.list(query.toString()).then(setInterviews).catch(console.error);
  }, [category]);

  return (
    <ProtectedRoute>
      <section className="space-y-4">
        <TrendBars points={analytics?.performanceTrends || []} />

        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-4 space-y-3">
          <h2 className="text-lg font-semibold">Interview Categories</h2>
          <select className="field max-w-xs" value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="">All categories</option>
            <option value="product">Product</option>
            <option value="system-design">System Design</option>
            <option value="data-structures">Data Structures</option>
          </select>
          <div className="text-sm text-slate-300 space-y-1">
            {interviews.map((interview) => (
              <p key={interview._id}>{interview.role} • {interview.category}</p>
            ))}
          </div>
        </div>
      </section>
    </ProtectedRoute>
  );
}
