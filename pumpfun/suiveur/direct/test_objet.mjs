// Le code réduit, avec un faux objet Cloudflare et de faux nœuds Solana.
import assert from 'node:assert/strict'; import {DatabaseSync} from 'node:sqlite';
import porte, {CopieurFictif} from './worker.min.js';
const db = new DatabaseSync(':memory:'); let reveil = null, code = 200; const appels = [];
const ctx = {storage: {sql: {exec: (q, ...a) => { const s = db.prepare(q); return /^SELECT/.test(q) ? s.all(...a) : (s.run(...a), []); }}, transactionSync: f => f(), getAlarm: async () => reveil, setAlarm: async t => { reveil = t; }}};
globalThis.fetch = async (u, o) => { appels.push(u); const l = JSON.parse(o.body); return u.includes('mainnet-beta') ? new Response('non', {status: code}) : Response.json(l.map(x => ({jsonrpc: '2.0', id: x.id, result: x.method === 'getSignaturesForAddress' ? [{signature: 's' + x.params[0], blockTime: Date.now() / 1000 - 100, slot: 1, err: null}] : null}))); };
const env = {HELIUS_SECRET: 'x'}; const o = new CopieurFictif(ctx, env); env.ROBOT = {idFromName: x => x, get: () => ({fetch: (r, i) => o.fetch(r instanceof Request ? r : new Request(r, i))})};
const j = async p => (await porte.fetch(new Request('https://r' + p), env)).json();
await j('/sante'); assert.ok(reveil); code = 429; for (let i = 0; i < 5; i++) await o.alarm();
const s = await j('/sante'); assert.equal(s.titulaires.length, 4); assert.equal(s.erreur, null); assert.equal(s.noeuds['api.mainnet-beta.solana.com'].refus, 1); assert.ok(s.noeuds['solana-rpc.publicnode.com'].ok >= 4);
assert.equal((await porte.fetch(new Request('https://r/helius', {method: 'POST', body: '[]'}), env)).status, 403);
assert.equal((await porte.fetch(new Request('https://r/helius', {method: 'POST', body: '[]', headers: {Authorization: 'x'}}), env)).status, 200);
assert.equal((await porte.fetch(new Request('https://r/helius', {method: 'POST', body: '[]', headers: {Authorization: 'undefined'}}), {...env, HELIUS_SECRET: undefined})).status, 404);
const o2 = new CopieurFictif(ctx, env); assert.equal(o2.e.titulaires.length, 4); assert.equal((await j('/etat.json')).trades.length, 0);
console.log('OK objet');
