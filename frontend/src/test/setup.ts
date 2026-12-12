// Environnement de test DOM (jsdom). Aucune donnee patient, aucun reseau reel.
import { afterEach } from "vitest";
import { cleanup } from "@testing-library/react";

afterEach(() => {
  cleanup();
});
