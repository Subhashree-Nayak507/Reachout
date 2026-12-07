export async function api(path, { method = "GET", json, form } = {}) {
  const opts = { method };
  if (form) opts.body = form;
  else if (json !== undefined) {
    opts.headers = { "Content-Type": "application/json" };
    opts.body = JSON.stringify(json);
  }
  let res;
  try {
    res = await fetch("/api/" + path, opts);
  } catch {
    throw new Error("Cannot reach the server. Is it running on port 8000?");
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Something went wrong");
  return data;
}

export const STATUS_LABELS = {
  drafted: "Drafted",
  test_sent: "Test sent",
  replied: "Replied",
  meeting: "Meeting",
  no_response: "No response",
  rejected: "Rejected",
};

export function timeAgo(seconds) {
  const diff = Date.now() / 1000 - seconds;
  if (diff < 60) return "just now";
  if (diff < 3600) return `${Math.floor(diff / 60)} min ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} h ago`;
  return `${Math.floor(diff / 86400)} d ago`;
}
