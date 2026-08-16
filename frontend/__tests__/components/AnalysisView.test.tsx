import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { AnalysisView } from "@/app/components/AnalysisView";

describe("AnalysisView", () => {
  it("shows a placeholder when there are no attributes", () => {
    render(<AnalysisView attributes={null} />);
    expect(screen.getByText(/sube una imagen/i)).toBeInTheDocument();
  });

  it("test_analysis_displays_attributes: renders mood, composition and palette", () => {
    render(
      <AnalysisView
        attributes={{
          mood: "vibrant",
          composition: "rule-of-thirds",
          type: "photograph",
          palette: ["#112233", "#445566", "#778899"],
        }}
      />,
    );
    expect(screen.getByText(/vibrant/)).toBeInTheDocument();
    expect(screen.getByText(/rule-of-thirds/)).toBeInTheDocument();
    expect(screen.getByText("#112233")).toBeInTheDocument();
  });
});
