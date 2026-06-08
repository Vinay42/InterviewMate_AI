"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import ProtectedRoute from "@/components/ProtectedRoute";
import { interviewApi } from "@/services/api";

export default function NewInterviewPage() {
  const router = useRouter();
  const [form, setForm] = useState({
    role: "Software Engineer",
    experience: "Mid",
    techStack: "JavaScript, React, Node.js",
    interviewType: "Mixed",
    category: "product",
    toughness: "Mid",
    questionCount: 8,
    status: "scheduled",
  });
  const [resumeFile, setResumeFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      let created;
      if (resumeFile) {
        const fd = new FormData();
        Object.entries(form).forEach(([k, v]) => fd.append(k, v));
        fd.append("resume", resumeFile);
        created = await interviewApi.createWithResume(fd);
      } else {
        created = await interviewApi.create({
          ...form,
          techStack: form.techStack.split(",").map((item) => item.trim()),
        });
      }
      router.push(`/interviews/${created._id}`);
    } catch (err) {
      setError(err.message || "Failed to create interview");
    } finally {
      setBusy(false);
    }
  };

  return (
    <ProtectedRoute>
      <form onSubmit={submit} className="space-y-4 rounded-2xl border border-slate-800 bg-slate-900 p-6">
        <h1 className="text-2xl font-semibold text-white">Create Interview</h1>
        <div className="grid md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm text-slate-300 mb-2">Role</label>
            <input className="field" value={form.role} onChange={(e) => setForm((p) => ({ ...p, role: e.target.value }))} placeholder="Role" />
          </div>
          <div>
            <label className="block text-sm text-slate-300 mb-2">Experience</label>
            <input className="field" value={form.experience} onChange={(e) => setForm((p) => ({ ...p, experience: e.target.value }))} placeholder="Experience" />
          </div>
          <div>
            <label className="block text-sm text-slate-300 mb-2">Tech Stack</label>
            <input className="field" value={form.techStack} onChange={(e) => setForm((p) => ({ ...p, techStack: e.target.value }))} placeholder="JavaScript, React, Node.js" />
          </div>
          <div>
            <label className="block text-sm text-slate-300 mb-2">Interview Type</label>
            <select className="field" value={form.interviewType} onChange={(e) => setForm((p) => ({ ...p, interviewType: e.target.value }))}>
              <option>Technical</option>
              <option>Behavioral</option>
              <option>Mixed</option>
            </select>
          </div>
          <div>
            <label className="block text-sm text-slate-300 mb-2">Category</label>
            <select className="field" value={form.category} onChange={(e) => setForm((p) => ({ ...p, category: e.target.value }))}>
              <option value="product">Product</option>
              <option value="system-design">System Design</option>
              <option value="data-structures">Data Structures</option>
            </select>
          </div>
          <div>
            <label className="block text-sm text-slate-300 mb-2">Toughness</label>
            <select className="field" value={form.toughness} onChange={(e) => setForm((p) => ({ ...p, toughness: e.target.value }))}>
              <option value="Low">Low</option>
              <option value="Mid">Mid</option>
              <option value="High">High</option>
            </select>
          </div>
          <div>
            <label className="block text-sm text-slate-300 mb-2">Question Count</label>
            <input className="field" type="number" min={3} max={20} value={form.questionCount} onChange={(e) => setForm((p) => ({ ...p, questionCount: Number(e.target.value) }))} />
          </div>
        </div>

        <div>
          <label className="text-sm text-slate-300">Resume Upload (PDF/TXT)</label>
          <input
            type="file"
            accept=".pdf,.txt"
            className="field mt-2"
            onChange={(e) => setResumeFile(e.target.files?.[0] || null)}
          />
        </div>

        {error && <p className="text-sm text-rose-300">{error}</p>}

        <button disabled={busy} className="btn-primary">
          {busy ? "Generating..." : "Create Interview"}
        </button>
      </form>
    </ProtectedRoute>
  );
}
