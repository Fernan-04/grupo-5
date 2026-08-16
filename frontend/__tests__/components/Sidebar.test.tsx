import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { Sidebar } from "@/app/components/Sidebar";

describe("Sidebar", () => {
  it("test_layout_renders: renders the logo and nav", () => {
    render(<Sidebar />);
    expect(screen.getByText("Suite Visual")).toBeInTheDocument();
    expect(screen.getByText("Galería")).toBeInTheDocument();
  });
});
