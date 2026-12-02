// Uso: node render.mjs <props.json> <saida.mp4>
// Renderiza a composição "Meme" sem áudio (o áudio é mixado e unido pelo build.py com FFmpeg).
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const dir = path.dirname(fileURLToPath(import.meta.url));
const [, , propsPath, out] = process.argv;
if (!propsPath || !out) {
  console.error('uso: node render.mjs <props.json> <saida.mp4>');
  process.exit(1);
}
const inputProps = JSON.parse(fs.readFileSync(propsPath, 'utf8'));

// Navegador: variável REMOTION_CHROME, Chromium do Playwright (pré-instalado na nuvem) ou o padrão do Remotion.
const candidatos = [
  process.env.REMOTION_CHROME,
  '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell',
  ...(() => {
    try {
      return fs
        .readdirSync('/opt/pw-browsers')
        .filter((d) => d.startsWith('chromium_headless_shell'))
        .flatMap((d) => [
          `/opt/pw-browsers/${d}/chrome-headless-shell-linux64/chrome-headless-shell`,
          `/opt/pw-browsers/${d}/chrome-linux/headless_shell`,
        ]);
    } catch {
      return [];
    }
  })(),
].filter((p) => p && fs.existsSync(p));
const browserExecutable = candidatos[0] ?? null;

const serveUrl = await bundle({entryPoint: path.join(dir, 'src/index.ts'), publicDir: path.join(dir, 'public')});
const composition = await selectComposition({serveUrl, id: inputProps.tema === 'documentario' ? 'Documentario' : 'Meme', inputProps, browserExecutable, logLevel: 'error'});
let ultimo = -1;
await renderMedia({
  composition,
  serveUrl,
  codec: 'h264',
  crf: 20,
  pixelFormat: 'yuv420p',
  outputLocation: out,
  inputProps,
  muted: true,
  logLevel: 'error',
  browserExecutable,
  concurrency: Math.max(1, os.cpus().length),
  chromiumOptions: {gl: 'swangle'},
  onProgress: ({progress}) => {
    const p = Math.floor(progress * 10);
    if (p !== ultimo) {
      ultimo = p;
      process.stdout.write(`render ${p * 10}%\n`);
    }
  },
});
console.log('ok', out);
