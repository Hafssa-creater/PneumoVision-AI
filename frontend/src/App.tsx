import { useEffect, useState } from "react";
import { MockBanner } from "./components/Warning";
import { AboutPage } from "./pages/AboutPage";
import { AnalyzePage } from "./pages/AnalyzePage";
import { HomePage } from "./pages/HomePage";
import { PerformancePage } from "./pages/PerformancePage";
import { ServiceProvider, useService } from "./state/service";

const PAGES = {
  "/": { label: "Accueil", Component: HomePage },
  "/analyser": { label: "Analyser", Component: AnalyzePage },
  "/performances": { label: "Performances", Component: PerformancePage },
  "/a-propos": { label: "À propos", Component: AboutPage },
} as const;
type Route = keyof typeof PAGES;

function currentRoute(): Route {
  const path = window.location.hash.replace(/^#/, "") || "/";
  return path in PAGES ? (path as Route) : "/";
}

function Shell() {
  const [route, setRoute] = useState<Route>(currentRoute);
  const { devMock, ready } = useService();

  useEffect(() => {
    const onHash = () => {
      setRoute(currentRoute());
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  const { Component } = PAGES[route];
  const lamp = ready === null ? "bg-edge-strong" : ready.status === "ok" ? "bg-lumen" : "bg-caution";

  return (
    <div className="flex min-h-dvh flex-col">
      <a href="#contenu" className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-3 focus:z-10 focus:bg-plate focus:px-3 focus:py-2">
        Aller au contenu
      </a>
      {devMock ? <MockBanner /> : null}
      <header className="border-b border-edge">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-5 py-4">
          <a href="#/" className="flex items-center gap-3 text-silver">
            <img src="/favicon.svg" alt="" className="size-8" />
            <span className="text-lg font-semibold tracking-tight">PneumoVision AI</span>
          </a>
          <nav aria-label="Navigation principale">
            <ul className="flex flex-wrap gap-1 text-sm">
              {(Object.keys(PAGES) as Route[]).map((key) => (
                <li key={key}>
                  <a href={`#${key}`} aria-current={route === key ? "page" : undefined}
                    className="rounded-md px-3 py-2 text-silver-dim hover:text-silver aria-[current=page]:bg-plate-raised aria-[current=page]:text-silver">
                    {PAGES[key].label}
                  </a>
                </li>
              ))}
            </ul>
          </nav>
          <p className="flex items-center gap-2 text-sm text-silver-dim">
            <span aria-hidden className={`size-2 rounded-full ${lamp}`} />
            {ready === null ? "Service non joint" : ready.status === "ok" ? "Modèle prêt" : "Modèle non prêt"}
          </p>
        </div>
      </header>
      <main id="contenu" className="flex-1">
        <Component />
      </main>
      <footer className="border-t border-edge">
        <p className="mx-auto max-w-7xl px-5 py-5 text-xs text-silver-dim">
          Prototype de recherche non clinique. ENSA Béni Mellal, 2026. Aucune image n'est conservée par le service.
        </p>
      </footer>
    </div>
  );
}

export default function App() {
  return (
    <ServiceProvider>
      <Shell />
    </ServiceProvider>
  );
}
