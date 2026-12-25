import type { Analysis } from "../types";
export async function request(path: string, body?: FormData | string) {
  // Vercel, the local Vite proxy and Compose all expose the same public path.
  const res = await fetch(`/api/v1/${path}`, {
    method: body ? "POST" : "GET",
    body,
    headers:
      typeof body === "string" ? { "Content-Type": "application/json" } : {},
    signal: AbortSignal.timeout(40000),
  });
  if (!res.ok)
    throw Error(
      (await res.json().catch(() => null))?.error?.message ||
        "Request failed. Check your inputs and retry.",
    );
  return res;
}
export async function analyze(data: FormData): Promise<Analysis> {
  return (await request("analyze", data)).json();
}
export async function download(a: Analysis) {
  const blob = await (
    await request("report/generate", JSON.stringify(a))
  ).blob();
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "resume-analysis.pdf";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 10000);
}
