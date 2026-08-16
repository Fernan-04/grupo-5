import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { UploadForm } from "@/app/components/UploadForm";

describe("UploadForm", () => {
  it("test_upload_component_renders: renders input and disabled button", () => {
    render(<UploadForm onAnalyze={() => {}} />);
    expect(screen.getByLabelText("Imagen de referencia")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /analizar/i })).toBeDisabled();
  });

  it("test_upload_sends_file: enables and calls onAnalyze with the file", async () => {
    const onAnalyze = vi.fn();
    render(<UploadForm onAnalyze={onAnalyze} />);

    const file = new File(["data"], "ref.png", { type: "image/png" });
    const input = screen.getByLabelText("Imagen de referencia") as HTMLInputElement;
    await userEvent.upload(input, file);

    const button = screen.getByRole("button", { name: /analizar/i });
    expect(button).toBeEnabled();
    await userEvent.click(button);

    expect(onAnalyze).toHaveBeenCalledOnce();
    expect(onAnalyze).toHaveBeenCalledWith(file);
  });
});
