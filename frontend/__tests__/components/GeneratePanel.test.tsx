import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { GeneratePanel } from "@/app/components/GeneratePanel";

const PRESETS = [
  { id: 1, name: "Retrato", slug: "retrato", description: "" },
  { id: 2, name: "Producto", slug: "producto", description: "" },
];

describe("GeneratePanel", () => {
  it("test_presets_list_displays: renders the preset options", () => {
    render(<GeneratePanel presets={PRESETS} onGenerate={() => {}} />);
    expect(screen.getByRole("option", { name: "Retrato" })).toBeInTheDocument();
    expect(screen.getByRole("option", { name: "Producto" })).toBeInTheDocument();
  });

  it("test_generate_button_triggers: calls onGenerate with prompt and preset", async () => {
    const onGenerate = vi.fn();
    render(<GeneratePanel presets={PRESETS} onGenerate={onGenerate} />);

    await userEvent.type(screen.getByLabelText("Prompt"), "a red car");
    await userEvent.click(screen.getByRole("button", { name: /generar/i }));

    expect(onGenerate).toHaveBeenCalledWith("a red car", "retrato");
  });
});
