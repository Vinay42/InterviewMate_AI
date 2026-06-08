"use client";

import { useEffect, useMemo, useState } from "react";
import ProtectedRoute from "@/components/ProtectedRoute";
import InterviewCard from "@/components/InterviewCard";
import TrendBars from "@/components/TrendBars";
import { interviewApi, userApi } from "@/services/api";

export default function DashboardPage() {
  const [interviews, setInterviews] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");

  useEffect(() => {
    const load = async () => {
      const query = new URLSearchParams();
      if (search) query.set("search", search);
      if (status) query.set("status", status);

      const [items, metrics] = await Promise.all([
        interviewApi.list(query.toString()),
        userApi.analytics(),
      ]);

      setInterviews(items);
      setAnalytics(metrics);
    };

    load().catch(console.error);
  }, [search, status]);

  const stats = useMemo(
    () => [
      { label: "Total Interviews", value: analytics?.totalInterviews ?? 0 },
      { label: "Completed", value: analytics?.completedInterviews ?? 0 },
      { label: "Upcoming", value: analytics?.upcomingInterviews ?? 0 },
    ],
    [analytics]
  );

  return (
    <ProtectedRoute>
      <section className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {stats.map((item) => (
            <div key={item.label} className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
              <p className="text-sm text-slate-400">{item.label}</p>
              <p className="text-3xl font-bold text-cyan-300">{item.value}</p>
            </div>
          ))}
        </div>

        <TrendBars points={analytics?.performanceTrends || []} />

        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-4 flex flex-col md:flex-row gap-3">
          <input
            className="field"
            placeholder="Search by role"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select className="field" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All statuses</option>
            <option value="scheduled">Scheduled</option>
            <option value="completed">Completed</option>
          </select>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {interviews.map((interview) => (
            <InterviewCard key={interview._id} interview={interview} />
          ))}
        </div>
      </section>
    </ProtectedRoute>
  );
}
