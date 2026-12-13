import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Viewer } from "../components/Viewer";

describe("Viewer", () => {
  it("place image et carte dans le meme repere aux dimensions canoniques", () => {
    const xai = { height: 30, width: 50, heatmap: new Float32Array(1500), mask: new Uint8Array(1500).fill(1) };
    const { container } = render(<Viewer imageUrl="blob:test" hw={[30, 50]} xai={xai} xaiMessage={null} />);
    const image = screen.getByAltText(/Image canonique analysée, 50 × 30 px/);
    const canvas = container.querySelector("canvas");
    expect(canvas?.width).toBe(50);
    expect(canvas?.height).toBe(30);
    expect(image.parentElement).toBe(canvas?.parentElement);
  });

  it("affiche la raison quand aucune carte n'est disponible", () => {
    render(<Viewer imageUrl="blob:test" hw={[30, 50]} xai={null} xaiMessage="Grad-CAM n'a pas été demandée." />);
    expect(screen.getByText("Grad-CAM n'a pas été demandée.")).toBeTruthy();
    expect(screen.queryByLabelText("Opacité")).toBeNull();
  });
});
