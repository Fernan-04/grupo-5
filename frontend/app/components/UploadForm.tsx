"use client";

import { useState } from "react";

export interface UploadFormProps {
  onAnalyze: (file: File) => void;
  loading?: boolean;
}

export function UploadForm({ onAnalyze, loading = false }: UploadFormProps) {
  const [file, setFile] = useState<File | null>(null);

  return (
    <div className="upload-form">
      <h2>1. Imagen de referencia</h2>
      <input
        aria-label="Imagen de referencia"
        type="file"
        accept="image/*"
        onChange={(e) => setFile(e.target.files?.[0] ?? null)}
      />
      <button
        type="button"
        disabled={!file || loading}
        onClick={() => file && onAnalyze(file)}
      >
        {loading ? "Analizando…" : "Analizar estilo"}
      </button>
    </div>
  );
}
