const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const API_KEY = process.env.NEXT_PUBLIC_API_KEY ?? "dev-secret-key";

function authHeaders(extra: Record<string, string> = {}): Record<string, string> {
  return { "X-API-Key": API_KEY, ...extra };
}

export interface Project {
  id: number;
  name: string;
  style_attributes: Record<string, unknown> | null;
}

export interface Preset {
  id: number;
  name: string;
  slug: string;
  description: string;
}

export interface Generation {
  id: number;
  project_id: number;
  prompt: string;
  preset_slug: string;
  status: string;
  image_url: string | null;
}

export interface Analysis {
  project_id: number;
  attributes: Record<string, unknown>;
}

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`API ${res.status}: ${detail}`);
  }
  return res.json() as Promise<T>;
}

export async function createProject(name: string): Promise<Project> {
  const res = await fetch(`${BASE_URL}/api/projects`, {
    method: "POST",
    headers: authHeaders({ "Content-Type": "application/json" }),
    body: JSON.stringify({ name }),
  });
  return handle<Project>(res);
}

export async function analyze(projectId: number, file: File): Promise<Analysis> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${BASE_URL}/api/projects/${projectId}/analyze`, {
    method: "POST",
    headers: authHeaders(),
    body: form,
  });
  return handle<Analysis>(res);
}

export async function generate(
  projectId: number,
  prompt: string,
  presetSlug: string,
): Promise<Generation> {
  const res = await fetch(`${BASE_URL}/api/projects/${projectId}/generate`, {
    method: "POST",
    headers: authHeaders({ "Content-Type": "application/json" }),
    body: JSON.stringify({ prompt, preset_slug: presetSlug }),
  });
  return handle<Generation>(res);
}

export async function listGenerations(projectId: number): Promise<Generation[]> {
  const res = await fetch(`${BASE_URL}/api/projects/${projectId}/generations`, {
    headers: authHeaders(),
  });
  return handle<Generation[]>(res);
}

export async function listPresets(): Promise<Preset[]> {
  const res = await fetch(`${BASE_URL}/api/presets`, { headers: authHeaders() });
  return handle<Preset[]>(res);
}
