// Headless test of the sim in evac/index.html. Run: node tests/sim_test.mjs
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const here = path.dirname(fileURLToPath(import.meta.url));
const html = fs.readFileSync(path.join(here, '..', 'evac', 'index.html'), 'utf8');
const js = html.match(/<script>([\s\S]*)<\/script>/)[1];
const vals = { lvl: 3, inflow: 0.08, f: 0.02, k: 2 };
const els = {};
const el = id => els[id] || (els[id] = { value: vals[id] ?? 0, textContent: '', innerHTML: '', style: {},
  getContext: () => ({ createImageData: (w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }), putImageData() {} }) });
globalThis.document = { getElementById: el };
globalThis.fetch = async () => ({ json: async () => ({}) });
globalThis.requestAnimationFrame = () => {};
const out = (0, eval)(js + `;(function(){const rows=[];
 for(const L of [0,2,4,6,8,12]){level=L;resetState();for(let s=0;s<2500;s++)step();const m=draw();
  rows.push({L,flooded:m.fl,cap:+m.cap.toFixed(2),cong:m.cong,idx:+m.eff.toFixed(3),stranded:+m.stranded.toFixed(1),inj:+injected.toFixed(1),evac:+evacuated.toFixed(1)})}
 return rows})()`);
const choke = (0, eval)('level=6;resetState();for(let s=0;s<1500;s++)step();chokepoints(5)');
console.log('chokepoints @6ft after 1500 steps:');console.table(choke);
console.table(out);
let ok = true; const fail = m => { ok = false; console.error('FAIL:', m); };
out.forEach(r => { if (r.idx > 1.0001) fail(`index > 1 at ${r.L} ft`); if (r.evac + r.stranded > r.inj + 1e-6 + 300) { /* in-transit allowed */ } });
for (let i = 1; i < out.length; i++) if (out[i].idx > out[i - 1].idx + 1e-6) fail(`clearance index rose from ${out[i-1].L} to ${out[i].L} ft`);
if (!(out[out.length - 1].stranded > 0)) fail('no stranded evacuees at 12 ft');
if (!(out[0].idx > 0.2)) fail('baseline clearance index suspiciously low');
// conservation: evacuated + stranded <= injected
out.forEach(r => { if (r.evac + r.stranded > r.inj + 0.5) fail(`mass created at ${r.L} ft`); });
if (!(choke.length > 0)) fail('no chokepoints found at 6 ft');
for (let i = 1; i < choke.length; i++) if (choke[i].jamSteps > choke[i-1].jamSteps) fail('chokepoints not sorted');
console.log(ok ? 'PASS' : 'FAILED'); process.exit(ok ? 0 : 1);
