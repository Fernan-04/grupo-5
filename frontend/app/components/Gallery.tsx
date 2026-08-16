import type { Generation } from "@/lib/api";

export interface GalleryProps {
  generations: Generation[];
}

export function Gallery({ generations }: GalleryProps) {
  if (generations.length === 0) {
    return <p className="muted">Aún no hay imágenes generadas.</p>;
  }

  return (
    <div className="gallery" aria-label="Galería">
      {generations.map((g) => (
        <figure key={g.id}>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={g.image_url ?? ""} alt={g.prompt} />
          <figcaption>{g.prompt}</figcaption>
        </figure>
      ))}
    </div>
  );
}
