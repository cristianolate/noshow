import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    // Angular's unit-test builder bundles each spec with the code it imports, and
    // Vitest's file-system module cache can then serve a stale bundle after a
    // non-spec file changes. Turn the cache off so reruns always test current code.
    fsModuleCache: false,
    // Ionic 8 importa directorios ESM (@ionic/core/components) que Node no resuelve: se procesan con Vite.
    server: { deps: { inline: [/@ionic\//] } },
  },
});
