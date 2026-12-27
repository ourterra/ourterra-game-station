import { defineConfig } from 'vite';

// Relative asset paths so the build also runs from a sub-folder (itch.io, portals, WebViews).
export default defineConfig({
  base: './',
  build: { chunkSizeWarningLimit: 1600 },
});
