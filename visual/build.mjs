// build.mjs: write the visual edition's pages. English into this repo, Chinese into the sibling Chinese repo.
//   node visual/build.mjs
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { page } from './src/ch01.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT = { en: path.resolve(HERE, '../docs/visual/ch01/index.html'), zh: path.resolve(HERE, '../../ai-agent-evaluation-ch/docs/visual/ch01/index.html') };
for (const [lang, file] of Object.entries(OUT)) { fs.mkdirSync(path.dirname(file), { recursive: true }); const html = page(lang); fs.writeFileSync(file, html); console.log(lang, file, (html.length / 1024).toFixed(0) + ' KB'); }
