import { defineConfig } from 'vite';

// Relative asset paths so the build also runs from a sub-folder.
export default defineConfig({
  base: './',
  build: { chunkSizeWarningLimit: 900 },
});
