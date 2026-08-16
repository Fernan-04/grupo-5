import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { Gallery } from "@/app/components/Gallery";

describe("Gallery", () => {
  it("shows a placeholder when empty", () => {
    render(<Gallery generations={[]} />);
    expect(screen.getByText(/aún no hay imágenes/i)).toBeInTheDocument();
  });

  it("test_gallery_displays_images: renders one image per generation", () => {
    render(
      <Gallery
        generations={[
          {
            id: 1,
            project_id: 1,
            prompt: "a cat",
            preset_slug: "retrato",
            status: "completed",
            image_url: "https://placehold.co/1024x1024/png?text=abc",
          },
        ]}
      />,
    );
    const img = screen.getByRole("img", { name: "a cat" });
    expect(img).toHaveAttribute("src", expect.stringContaining("placehold.co"));
  });
});
