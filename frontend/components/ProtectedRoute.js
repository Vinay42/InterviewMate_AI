"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/hooks/useAuth";

export default function ProtectedRoute({ children }) {
  const { loading, isAuthenticated } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !isAuthenticated) router.replace("/auth/login");
  }, [loading, isAuthenticated, router]);

  if (loading) return <p className="text-sm text-slate-400">Loading session...</p>;
  if (!isAuthenticated) return null;

  return children;
}
