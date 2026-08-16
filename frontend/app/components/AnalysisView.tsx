export interface AnalysisViewProps {
  attributes: Record<string, unknown> | null;
}

export function AnalysisView({ attributes }: AnalysisViewProps) {
  if (!attributes) {
    return <p className="muted">Sube una imagen para analizar su estilo.</p>;
  }

  const palette = (attributes.palette as string[] | undefined) ?? [];

  return (
    <div className="analysis">
      <h2>2. Estilo detectado</h2>
      <p>Mood: {String(attributes.mood ?? "—")}</p>
      <p>Composición: {String(attributes.composition ?? "—")}</p>
      <p>Tipo: {String(attributes.type ?? "—")}</p>
      <div aria-label="Paleta" className="palette">
        {palette.map((color) => (
          <span key={color} className="swatch" style={{ background: color }}>
            {color}
          </span>
        ))}
      </div>
    </div>
  );
}
