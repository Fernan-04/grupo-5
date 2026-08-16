"use client";

import { useEffect, useState } from "react";

import { AnalysisView } from "@/app/components/AnalysisView";
import { Gallery } from "@/app/components/Gallery";
import { GeneratePanel } from "@/app/components/GeneratePanel";
import { UploadForm } from "@/app/components/UploadForm";
import {
  analyze,
  createProject,
  generate,
  listGenerations,
  listPresets,
  type Generation,
  type Preset,
} from "@/lib/api";

export default function HomePage() {
  const [presets, setPresets] = useState<Preset[]>([]);
  const [projectId, setProjectId] = useState<number | null>(null);
  const [attributes, setAttributes] = useState<Record<string, unknown> | null>(null);
  const [generations, setGenerations] = useState<Generation[]>([]);
  const [busy, setBusy] = useState<"analyze" | "generate" | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listPresets().then(setPresets).catch((e) => setError(String(e)));
  }, []);

  async function handleAnalyze(file: File) {
    setError(null);
    setBusy("analyze");
    try {
      const project = await createProject(`Proyecto ${new Date().toLocaleString()}`);
      setProjectId(project.id);
      const result = await analyze(project.id, file);
      setAttributes(result.attributes);
      setGenerations([]);
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(null);
    }
  }

  async function handleGenerate(prompt: string, presetSlug: string) {
    if (projectId == null) return;
    setError(null);
    setBusy("generate");
    try {
      await generate(projectId, prompt, presetSlug);
      setGenerations(await listGenerations(projectId));
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(null);
    }
  }

  return (
    <>
      <h1>Suite Visual Profesional</h1>
      {error && <p role="alert" style={{ color: "#ff6b6b" }}>{error}</p>}

      <UploadForm onAnalyze={handleAnalyze} loading={busy === "analyze"} />
      <AnalysisView attributes={attributes} />
      <GeneratePanel
        presets={presets}
        disabled={attributes == null}
        loading={busy === "generate"}
        onGenerate={handleGenerate}
      />
      <section>
        <h2>4. Galería</h2>
        <Gallery generations={generations} />
      </section>
    </>
  );
}
