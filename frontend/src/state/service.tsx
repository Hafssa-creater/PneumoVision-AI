import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { api, ApiError, type ApiFailure } from "../api/client";
import type { ModelInfoResponse, ReadyResponse } from "../types/api";

interface ServiceState {
  healthOk: boolean | null;
  ready: ReadyResponse | null;
  readyFailure: ApiFailure | null;
  modelInfo: ModelInfoResponse | null;
  devMock: boolean;
  markDevMock: (value: boolean) => void;
  refresh: () => void;
}

const ServiceContext = createContext<ServiceState | null>(null);

/** Etat partage du service : health, readiness, model-info et marqueur du stub. */
export function ServiceProvider({ children }: { children: ReactNode }) {
  const [healthOk, setHealthOk] = useState<boolean | null>(null);
  const [ready, setReady] = useState<ReadyResponse | null>(null);
  const [readyFailure, setReadyFailure] = useState<ApiFailure | null>(null);
  const [modelInfo, setModelInfo] = useState<ModelInfoResponse | null>(null);
  const [devMock, setDevMock] = useState(false);
  const [tick, setTick] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    api.health(signal)
      .then((r) => { setHealthOk(true); setDevMock(r.devMock); })
      .catch((e: unknown) => { if (!(e instanceof ApiError && e.failure.kind === "aborted")) setHealthOk(false); });
    api.ready(signal)
      .then((r) => {
        setReady(r.data);
        setReadyFailure(null);
        setDevMock((previous) => previous || r.devMock);
        // Les metadonnees ne sont lues que pour un service pret. Leur absence (503,
        // par exemple pour un brouillon local) ne remet pas en cause la readiness.
        if (r.data.status === "ok") {
          api.modelInfo(signal)
            .then((m) => setModelInfo(m.data))
            .catch(() => setModelInfo(null));
        } else {
          setModelInfo(null);
        }
      })
      .catch((e: unknown) => {
        if (e instanceof ApiError && e.failure.kind === "aborted") return;
        setReady(null);
        setModelInfo(null);
        setReadyFailure(e instanceof ApiError ? e.failure : { kind: "transport", message: "Service injoignable." });
      });
    return () => controller.abort();
  }, [tick]);

  const markDevMock = useCallback((value: boolean) => setDevMock((previous) => previous || value), []);
  const refresh = useCallback(() => setTick((t) => t + 1), []);

  const value = useMemo(
    () => ({ healthOk, ready, readyFailure, modelInfo, devMock, markDevMock, refresh }),
    [healthOk, ready, readyFailure, modelInfo, devMock, markDevMock, refresh],
  );
  return <ServiceContext.Provider value={value}>{children}</ServiceContext.Provider>;
}

export function useService(): ServiceState {
  const value = useContext(ServiceContext);
  if (!value) throw new Error("ServiceProvider manquant");
  return value;
}
