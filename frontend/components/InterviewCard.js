import Link from "next/link";

export default function InterviewCard({ interview }) {
  return (
    <article className="rounded-2xl border border-slate-800 bg-slate-900 p-5 space-y-3">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-white">{interview.role}</h3>
        <span className="text-xs px-2 py-1 rounded-full border border-cyan-700 text-cyan-300">{interview.status}</span>
      </div>
      <p className="text-sm text-slate-300">{interview.experience} • {interview.interviewType}</p>
      <div className="flex flex-wrap gap-2">
        {(interview.techStack || []).map((tech) => (
          <span key={tech} className="text-xs px-2 py-1 rounded-md bg-slate-800 text-slate-200">{tech}</span>
        ))}
      </div>
      <div className="flex gap-2">
        <Link href={`/interviews/${interview._id}`} className="btn-secondary text-sm">Open</Link>
        <Link href={`/interviews/${interview._id}/feedback`} className="btn-primary text-sm">Feedback</Link>
      </div>
    </article>
  );
}
