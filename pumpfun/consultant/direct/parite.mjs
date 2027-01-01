// Parité avec l'apprentissage : notes du modèle, puis mesures refaites depuis les bougies. node parite.mjs notes.json bougies.json
import fs from 'node:fs'; import assert from 'node:assert'; import {note, mesures} from './consultant16.js';
const J = f => JSON.parse(fs.readFileSync(f)), M = J(new URL('modele.json', import.meta.url)); let d = 0, g = 0, n = 0;
for (const {x, p} of J(process.argv[2])) d = Math.max(d, Math.abs(note(M, x) - p)); console.log('notes, écart max', d.toExponential(1)); assert(d < 1e-6);
for (const {q, b, x, p} of J(process.argv[3])) { const z = mesures(b, q); z.x.forEach((v, i) => { const r = Math.abs(v - x[i]) / Math.max(1, Math.abs(x[i])); if (r > 1e-9) console.log(M.mesures[i], v, x[i]); g = Math.max(g, r); }); assert(Math.abs(note(M, z.x) - p) < 1e-6); n++; }
console.log(n, 'situations refaites depuis les bougies, écart relatif max', g.toExponential(1));
