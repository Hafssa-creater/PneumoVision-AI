import type { ReactNode } from "react";

interface WarningProps {
  title?: string;
  tone?: "caution" | "neutral";
  children: ReactNode;
}

/** Avertissement non clinique : toujours visible, jamais en couleur seule. */
export function Warning({ title, tone = "neutral", children }: WarningProps) {
  const border = tone === "caution" ? "border-caution/60" : "border-edge-strong";
  const mark = tone === "caution" ? "text-caution" : "text-silver-dim";
  return (
    <aside role="note" className={`flex gap-3 border-l-2 ${border} bg-plate/60 py-2.5 pl-3 pr-4 text-sm`}>
      <span aria-hidden className={`mt-px font-bold ${mark}`}>!</span>
      <div className="space-y-1 text-silver-dim">
        {title ? <p className="font-semibold text-silver">{title}</p> : null}
        <div>{children}</div>
      </div>
    </aside>
  );
}

/** Bandeau du stub de developpement : aucune prediction reelle. */
export function MockBanner() {
  return (
    <div role="status" className="border-b border-caution/40 bg-caution/10 text-caution">
      <p className="mx-auto max-w-7xl px-5 py-2 text-sm">
        <strong className="font-semibold">Mode mock de développement.</strong> Les scores et les cartes sont factices :
        aucun modèle IA n'est exécuté. Cet écran sert à démontrer l'API et le viewer, pas à analyser une radiographie.
      </p>
    </div>
  );
}
