"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/hooks/useAuth";

const links = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/interviews/new", label: "Create Interview" },
  { href: "/analytics", label: "Analytics" },
];

export default function Navbar() {
  const pathname = usePathname();
  const { isAuthenticated, logout } = useAuth();

  return (
    <header className="border-b border-slate-800 bg-slate-950/80 backdrop-blur sticky top-0 z-20">
      <div className="mx-auto max-w-6xl px-4 py-3 flex items-center justify-between">
        <Link href="/" className="text-lg font-semibold text-cyan-300">
          InterviewMate AI
        </Link>

        {isAuthenticated ? (
          <div className="flex items-center gap-3">
            {links.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className={`text-sm px-3 py-1.5 rounded-full border ${
                  pathname.startsWith(link.href)
                    ? "border-cyan-400 text-cyan-300"
                    : "border-slate-700 text-slate-300"
                }`}
              >
                {link.label}
              </Link>
            ))}
            <button
              onClick={logout}
              className="text-sm px-3 py-1.5 rounded-full border border-rose-500 text-rose-300"
            >
              Logout
            </button>
          </div>
        ) : (
          <Link href="/auth/login" className="text-sm px-3 py-1.5 rounded-full border border-cyan-500 text-cyan-300">
            Login
          </Link>
        )}
      </div>
    </header>
  );
}
