"use client";

import Link from "next/link";
import { useAuth } from "@/hooks/useAuth";

export default function HomePage() {
  const { isAuthenticated } = useAuth();

  return (
    <section className="space-y-6 py-12">
      <span className="inline-flex px-3 py-1 rounded-full border border-cyan-600 text-cyan-300 text-sm">
        AI Voice Interview Platform
      </span>
      <h1 className="text-4xl md:text-6xl font-bold leading-tight max-w-4xl">
        Prepare smarter with <span className="text-cyan-300">InterviewMate AI</span>
      </h1>
      <p className="text-slate-300 max-w-2xl">
        Generate role-specific interviews, practice with AI voice sessions, parse resumes, and track performance trends in one dark-first dashboard.
      </p>
      <div className="flex gap-3">
        <Link href={isAuthenticated ? "/dashboard" : "/auth/register"} className="btn-primary">
          {isAuthenticated ? "Open Dashboard" : "Get Started"}
        </Link>
        <Link href="/interviews/new" className="btn-secondary">
          Create Interview
        </Link>
      </div>
    </section>
  );
}
