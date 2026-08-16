"use client";

import { useState } from "react";

import type { Preset } from "@/lib/api";

export interface GeneratePanelProps {
  presets: Preset[];
  disabled?: boolean;
  loading?: boolean;
  onGenerate: (prompt: string, presetSlug: string) => void;
}

export function GeneratePanel({
  presets,
  disabled = false,
  loading = false,
  onGenerate,
}: GeneratePanelProps) {
  const [prompt, setPrompt] = useState("");
  const [presetSlug, setPresetSlug] = useState(presets[0]?.slug ?? "");

  return (
    <div className="generate-panel">
      <h2>3. Generar</h2>
      <label>
        Dirección de arte
        <select
          aria-label="Preset"
          value={presetSlug}
          onChange={(e) => setPresetSlug(e.target.value)}
        >
          {presets.map((p) => (
            <option key={p.slug} value={p.slug}>
              {p.name}
            </option>
          ))}
        </select>
      </label>
      <textarea
        aria-label="Prompt"
        placeholder="Describe la imagen a generar…"
        value={prompt}
        onChange={(e) => setPrompt(e.target.value)}
      />
      <button
        type="button"
        disabled={disabled || loading || !prompt.trim()}
        onClick={() => onGenerate(prompt, presetSlug)}
      >
        {loading ? "Generando…" : "Generar imagen"}
      </button>
    </div>
  );
}
