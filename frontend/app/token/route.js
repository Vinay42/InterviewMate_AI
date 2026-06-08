const API_ROOT = process.env.NEXT_PUBLIC_API_URL || "http://localhost:5000/api/v1";

function getBackendTokenBase() {
  try {
    const parsed = new URL(API_ROOT);
    return parsed.origin;
  } catch {
    return "http://localhost:5000";
  }
}

export async function GET(request) {
  const incoming = new URL(request.url);
  const target = new URL("/token", getBackendTokenBase());
  target.search = incoming.search;

  const response = await fetch(target.toString(), {
    method: "GET",
    cache: "no-store",
    headers: { "Content-Type": "application/json" },
  });

  const text = await response.text();
  return new Response(text, {
    status: response.status,
    headers: { "Content-Type": response.headers.get("Content-Type") || "application/json" },
  });
}

export async function POST(request) {
  const body = await request.text();
  const target = new URL("/token", getBackendTokenBase());

  const response = await fetch(target.toString(), {
    method: "POST",
    cache: "no-store",
    headers: { "Content-Type": "application/json" },
    body,
  });

  const text = await response.text();
  return new Response(text, {
    status: response.status,
    headers: { "Content-Type": response.headers.get("Content-Type") || "application/json" },
  });
}
