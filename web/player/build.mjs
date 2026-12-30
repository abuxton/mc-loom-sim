// Builds the lesson player into built/.
//
//   npm ci && node build.mjs            from the copy of Velxio's files in velxio/
//   node build.mjs --from <checkout>    take newer files from a Velxio checkout first
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const copy = path.join(here, 'velxio');
const out = path.join(here, 'built');

export async function bundle(velxio, entry, outfile, more = {}) {
  const result = await build({
    entryPoints: [entry], outfile,
    bundle: true, format: 'esm', target: 'es2022', metafile: true, logLevel: 'error',
    nodePaths: [path.join(here, 'node_modules')],
    tsconfigRaw: {},
    define: { 'import.meta.env': '{}' },
    pure: ['console.log'], minifySyntax: true,         // Velxio reports every start and stop
    plugins: [{
      name: 'velxio',
      setup(b) { b.onResolve({ filter: /^velxio\// }, (a) => b.resolve('./' + a.path.slice(7), { kind: a.kind, resolveDir: velxio })); },
    }],
    ...more,
  });
  return Object.keys(result.metafile.inputs).map((f) => path.resolve(f)).filter((f) => f.startsWith(velxio + path.sep));
}

const player = (velxio) => bundle(velxio, path.join(here, 'src/player.ts'), path.join(out, 'player.js'), {
  minify: true,
  banner: { js: '/* Mega lesson player. AGPL-3.0-only. Source: https://github.com/abuxton/mc-loom-sim/tree/main/web/player\n   Built from Velxio (C) David Montero Crespo and contributors, https://github.com/davidmonterocrespo24/velxio */' },
});

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  fs.mkdirSync(out, { recursive: true });
  const from = process.argv.indexOf('--from');
  if (from > 0) {
    const checkout = path.resolve(process.argv[from + 1]);
    const source = path.join(checkout, 'frontend/src');
    const used = await player(source);
    fs.rmSync(copy, { recursive: true, force: true });
    for (const file of used) {
      const to = path.join(copy, path.relative(source, file));
      fs.mkdirSync(path.dirname(to), { recursive: true });
      fs.copyFileSync(file, to);
    }
    fs.copyFileSync(path.join(checkout, 'LICENSE'), path.join(copy, 'LICENSE'));
    const commit = execFileSync('git', ['-C', checkout, 'rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
    fs.writeFileSync(path.join(copy, 'COMMIT'), commit + '\n');
    console.log(`Copied ${used.length} files from Velxio ${commit.slice(0, 7)}`);
  }
  await player(copy);
  fs.copyFileSync(path.join(here, 'player.css'), path.join(out, 'player.css'));
  for (const f of fs.readdirSync(out)) console.log(`${String(Math.round(fs.statSync(path.join(out, f)).size / 1024)).padStart(5)} KB  built/${f}`);
}
