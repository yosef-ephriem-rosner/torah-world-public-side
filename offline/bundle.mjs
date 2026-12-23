// esbuild: engine.js = worker code + SQLite. The worker's embedded copy of the web page (assets.js) is left out.
import { build } from 'esbuild';
await build({ entryPoints: [new URL('src/engine.js', import.meta.url).pathname], outfile: process.argv[2], bundle: true, minify: true, format: 'iife', target: ['chrome90', 'firefox113'], loader: { '.sql': 'text' }, external: ['node:*', 'fs', 'path', 'crypto'], logLevel: 'warning',
  plugins: [{ name: 'noassets', setup(b) { b.onLoad({ filter: /worker[\\/]assets\.js$/ }, () => ({ contents: 'export default {}' })); } }] });
