import {defineConfig} from 'vite';
import motionCanvasPlugin from '@motion-canvas/vite-plugin';

// The plugin ships as CommonJS; in an ES module package its function sits on `.default`.
const motionCanvas = ((motionCanvasPlugin as unknown as {default?: typeof motionCanvasPlugin}).default ??
  motionCanvasPlugin) as typeof motionCanvasPlugin;

// The editor (npm start) previews the film with its soundtrack; tools/render.mjs and tools/still.mjs
// drive the same drawing code headless through render.html.
export default defineConfig({
  plugins: [motionCanvas({project: './src/project.ts'})],
  server: {port: 9000, fs: {allow: ['..']}},
});
