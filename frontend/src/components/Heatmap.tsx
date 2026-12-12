import { useEffect, useRef } from "react";
import type { DecodedXai } from "../types/api";

// Palette « inferno » (perceptuellement ordonnee, lisible en niveaux de gris).
// La palette et l'alpha sont des choix d'AFFICHAGE : les valeurs de la carte
// recue ne sont ni renormalisees ni lissees.
const STOPS: [number, [number, number, number]][] = [
  [0.0, [0, 0, 4]],
  [0.18, [50, 10, 94]],
  [0.36, [120, 28, 109]],
  [0.54, [188, 55, 84]],
  [0.72, [237, 105, 37]],
  [0.88, [251, 182, 26]],
  [1.0, [252, 255, 164]],
];

export const INFERNO_LUT: Uint8ClampedArray = (() => {
  const lut = new Uint8ClampedArray(256 * 3);
  for (let i = 0; i < 256; i += 1) {
    const t = i / 255;
    let k = 0;
    while (k < STOPS.length - 2 && t > STOPS[k + 1]![0]) k += 1;
    const [t0, c0] = STOPS[k]!;
    const [t1, c1] = STOPS[k + 1]!;
    const u = (t - t0) / (t1 - t0);
    for (let c = 0; c < 3; c += 1) lut[i * 3 + c] = Math.round(c0[c]! + (c1[c]! - c0[c]!) * u);
  }
  return lut;
})();

/** Coloriser la carte : pixel non couvert (masque 0) => totalement transparent. */
export function colorize(xai: DecodedXai, target: ImageData): void {
  const { heatmap, mask } = xai;
  const out = target.data;
  for (let i = 0; i < heatmap.length; i += 1) {
    const o = i * 4;
    if (mask[i] === 0) {
      out[o + 3] = 0;
      continue;
    }
    const v = heatmap[i]!;
    const idx = Math.min(255, Math.max(0, Math.round(v * 255))) * 3;
    out[o] = INFERNO_LUT[idx]!;
    out[o + 1] = INFERNO_LUT[idx + 1]!;
    out[o + 2] = INFERNO_LUT[idx + 2]!;
    // Rampe d'alpha d'affichage : les faibles contributions restent transparentes
    // (pas de voile sombre sur l'image) ; l'opacite globale est un style CSS.
    const ramp = Math.min(1, Math.max(0, (v - 0.05) / 0.55));
    out[o + 3] = Math.round(255 * Math.pow(ramp, 0.8));
  }
}

interface HeatmapProps {
  xai: DecodedXai;
  opacity: number;
  visible: boolean;
  className?: string;
}

/** Couche Grad-CAM : canvas aux dimensions canoniques exactes (Hc × Wc). */
export function Heatmap({ xai, opacity, visible, className = "" }: HeatmapProps) {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = ref.current;
    const context = canvas?.getContext("2d");
    if (!canvas || !context) return;
    const image = context.createImageData(xai.width, xai.height);
    colorize(xai, image);
    context.putImageData(image, 0, 0);
    return () => context.clearRect(0, 0, canvas.width, canvas.height);
  }, [xai]);

  return (
    <canvas
      ref={ref}
      width={xai.width}
      height={xai.height}
      aria-hidden
      className={`pointer-events-none absolute inset-0 h-full w-full transition-opacity duration-500 ${className}`}
      style={{ opacity: visible ? opacity : 0 }}
    />
  );
}
