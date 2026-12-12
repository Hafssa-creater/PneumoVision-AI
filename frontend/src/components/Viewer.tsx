import { useId, useState } from "react";
import type { DecodedXai } from "../types/api";
import { dims } from "../lib/format";
import { Heatmap } from "./Heatmap";

interface ViewerProps {
  imageUrl: string;
  hw: [number, number];
  xai: DecodedXai | null;
  xaiMessage: string | null;
}

type Zoom = "fit" | number;
const ZOOMS = [0.5, 1, 2, 4];

/**
 * Viewer leger : image canonique et couche Grad-CAM dans le MEME rectangle,
 * memes dimensions naturelles (Hc, Wc), meme zoom. Le pixel [i, j] de la carte
 * recouvre le pixel [i, j] de l'image (centre en (j + 0,5 ; i + 0,5)).
 */
export function Viewer({ imageUrl, hw, xai, xaiMessage }: ViewerProps) {
  const [zoom, setZoom] = useState<Zoom>("fit");
  const [opacity, setOpacity] = useState(0.7);
  const [showCam, setShowCam] = useState(true);
  const sliderId = useId();
  const [height, width] = hw;
  const pixelated = zoom !== "fit" && zoom >= 2;

  const stageStyle =
    zoom === "fit"
      ? { aspectRatio: `${width} / ${height}`, width: `min(100%, calc(68vh * ${width / height}))` }
      : { width: `${width * zoom}px`, height: `${height * zoom}px` };

  const step = (direction: 1 | -1) => {
    const current = zoom === "fit" ? 1 : zoom;
    const index = ZOOMS.indexOf(current);
    const next = ZOOMS[Math.min(ZOOMS.length - 1, Math.max(0, (index === -1 ? 1 : index) + direction))]!;
    setZoom(next);
  };

  return (
    <figure className="flex h-full flex-col gap-3">
      <div className="lightbox relative grid min-h-[22rem] flex-1 place-items-center overflow-auto rounded-md p-4">
        <div className="relative shrink-0" style={stageStyle}>
          <img
            src={imageUrl}
            alt={`Image canonique analysée, ${dims(hw)}`}
            className="absolute inset-0 h-full w-full select-none"
            style={{ imageRendering: pixelated ? "pixelated" : "auto" }}
            draggable={false}
          />
          {xai ? (
            <Heatmap
              xai={xai}
              opacity={opacity}
              visible={showCam}
              className={pixelated ? "[image-rendering:pixelated]" : ""}
            />
          ) : null}
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-x-6 gap-y-3 text-sm">
        <div className="flex items-center rounded-md border border-edge" role="group" aria-label="Zoom">
          <button type="button" onClick={() => setZoom("fit")} aria-pressed={zoom === "fit"}
            className="px-3 py-1.5 aria-pressed:bg-plate-raised aria-pressed:text-silver text-silver-dim hover:text-silver">
            Ajuster
          </button>
          <button type="button" onClick={() => setZoom(1)} aria-pressed={zoom === 1}
            className="border-l border-edge px-3 py-1.5 tabular aria-pressed:bg-plate-raised aria-pressed:text-silver text-silver-dim hover:text-silver">
            100 %
          </button>
          <button type="button" onClick={() => step(-1)} aria-label="Dézoomer"
            className="border-l border-edge px-3 py-1.5 text-silver-dim hover:text-silver">−</button>
          <button type="button" onClick={() => step(1)} aria-label="Zoomer"
            className="border-l border-edge px-3 py-1.5 text-silver-dim hover:text-silver">+</button>
        </div>

        {xai ? (
          <>
            <label className="flex cursor-pointer items-center gap-2 text-silver">
              <input type="checkbox" checked={showCam} onChange={(e) => setShowCam(e.target.checked)}
                className="size-4 accent-lumen" />
              Superposer Grad-CAM
            </label>
            <div className="flex items-center gap-2">
              <label htmlFor={sliderId} className="text-silver-dim">Opacité</label>
              <input id={sliderId} type="range" min={0} max={1} step={0.05} value={opacity}
                onChange={(e) => setOpacity(Number(e.target.value))} disabled={!showCam}
                className="w-28 accent-lumen disabled:opacity-40" />
              <span className="w-10 tabular text-silver-dim">{Math.round(opacity * 100)} %</span>
            </div>
            <div className="flex items-center gap-2 text-xs text-silver-dim">
              <span>faible</span>
              <span aria-hidden className="heat-legend h-2 w-24 rounded-sm" />
              <span>forte contribution relative</span>
            </div>
          </>
        ) : (
          <p className="text-silver-dim">{xaiMessage}</p>
        )}
      </div>
      <figcaption className="text-xs text-silver-dim">
        Image canonique {dims(hw)} renvoyée par le moteur ; la carte lui est alignée pixel à pixel.
        Les zones hors couverture du masque restent transparentes.
      </figcaption>
    </figure>
  );
}
