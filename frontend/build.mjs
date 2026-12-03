import { build } from 'esbuild';
import { fileURLToPath } from 'node:url';

// One same-origin bundle, collected and fingerprinted by Django/WhiteNoise.
await build({
  entryPoints: [fileURLToPath(new URL('./src/main.jsx', import.meta.url))],
  outfile: fileURLToPath(new URL('../blog/static/blog/react/pages.js', import.meta.url)),
  bundle: true,
  minify: true,
  jsx: 'automatic',
  format: 'iife',
  target: ['es2020'],
  define: { 'process.env.NODE_ENV': '"production"' },
  legalComments: 'eof',
});
