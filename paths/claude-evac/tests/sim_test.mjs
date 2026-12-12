// Headless test of the sim in evac/index.html. Run: node tests/sim_test.mjs
// Everything runs inside ONE eval of the page script so `level`, `B`, `elev`... are the page's real bindings.
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const here = path.dirname(fileURLToPath(import.meta.url));
const html = fs.readFileSync(process.env.SIM_HTML || path.join(here, '..', 'evac', 'index.html'), 'utf8');
const js = html.match(/<script type="module">([\s\S]*)<\/script>/)[1];
const vals = { lvl: 3, inflow: 0.28, keys: 10, f: 0.02, k: 2 };   // = the page's slider defaults
const els = {};
const el = id => els[id] || (els[id] = { value: vals[id] ?? 0, textContent: '', innerHTML: '', style: {}, disabled: false,
  getContext: () => ({ createImageData: (w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }), putImageData() {} }) });
globalThis.document = { getElementById: el };
const gridPath = path.join(path.dirname(process.env.SIM_HTML || path.join(here, '..', 'evac', 'index.html')), 'grid.json');
globalThis.fetch = async u => String(u).includes('grid.json') ? ({ json: async () => JSON.parse(fs.readFileSync(gridPath, 'utf8')) }) : ({ json: async () => ({}) });
globalThis.requestAnimationFrame = () => {};
globalThis.setTimeout = f => f();

const harness = `;(function(){
  const sumB=()=>{let s=0;for(const i of roadIdx)s+=B[i];return s};
  // raw balance: everything injected is evacuated, permanently stranded, or still on the road (B)
  const residual=()=>injected-evacuated-stranded-sumB();
  const run=(L,steps=2500,prep)=>{level=L;if(prep)prep();resetState();for(let s=0;s<steps;s++)step();return draw()};
  const out={};
  // 1. sweep incl. 10 ft
  out.sweep=[0,2,4,6,8,10,12].map(L=>{const m=run(L);return {L,flooded:m.fl,cap:+m.cap.toFixed(2),cong:m.cong,idx:+m.eff.toFixed(3),stranded:+m.stranded.toFixed(1),inj:+injected.toFixed(1),evac:+evacuated.toFixed(1),resid:Math.abs(residual())}});
  // 2. forced all-exits-closed at 0 ft
  const saved=roadIdx.filter(i=>exit[i]);
  const m2=run(0,2500,()=>{for(const i of saved)exit[i]=0});
  out.allExitsClosed={evac:evacuated,inj:injected,stranded:m2.stranded,resid:Math.abs(residual()),exitsReachable:roadIdx.filter(i=>Dx[i]>=0).length};
  for(const i of saved)exit[i]=1;
  // 3. sabotage self-check: deleting evacuees on the final step must be detected by the residual
  $('inflow').value=1.2;run(0,2499);B.fill(0);step();out.sabotageResid=Math.abs(residual());$('inflow').value=0.28;
  // 4. paused flood: raise water after a run; occupants of newly flooded roads must show as stranded immediately
  run(0);const before=draw().stranded;level=12;computeFlood();let closedOcc=0;for(const i of roadIdx)if(!open[i])closedOcc+=B[i];
  out.paused={before:+before.toFixed(1),closedOcc:+closedOcc.toFixed(1),after:+draw().stranded.toFixed(1)};
  // 5. chokepoints at a REAL 6 ft run (not 12)
  $('inflow').value=1.2;const m5=run(6,1500);$('inflow').value=0.28;out.choke={levelUsed:level,flooded:m5.fl,rows:chokepoints(5)};
  return out})()`;
const out = await (0, eval)('(async()=>{' + js + '\nreturn ' + harness.replace(/^;/, '') + '})()');
console.table(out.sweep);
console.log('all exits closed:', out.allExitsClosed);
console.log('sabotage residual (must be large):', out.sabotageResid.toFixed(1));
console.log('paused flood:', out.paused);
console.log('chokepoints @', out.choke.levelUsed, 'ft (flooded cells', out.choke.flooded + '):'); console.table(out.choke.rows);

let ok = true; const fail = m => { ok = false; console.error('FAIL:', m); };
const TOL = 0.05;
for (const r of out.sweep) {
  if (r.idx > 1.0001) fail(`clearance > 1 at ${r.L} ft`);
  if (r.resid > TOL) fail(`mass not conserved at ${r.L} ft (residual ${r.resid})`);
}
for (let i = 1; i < out.sweep.length; i++) if (out.sweep[i].idx > out.sweep[i - 1].idx + 1e-6) fail(`clearance rose from ${out.sweep[i-1].L} to ${out.sweep[i].L} ft`);
if (!out.sweep.some(r => r.L === 10)) fail('10 ft missing from sweep');
if (!(out.sweep[0].idx > 0.2)) fail('baseline clearance suspiciously low');
if (!(out.sweep.at(-1).stranded > 0)) fail('no stranded evacuees at 12 ft');
const a = out.allExitsClosed;
if (a.evac !== 0) fail('evacuees reached an exit although all exits are closed');
if (a.exitsReachable !== 0) fail('roads still have an exit path with all exits closed');
if (a.resid > TOL) fail('mass not conserved with all exits closed');
if (a.stranded < 0.95 * a.inj) fail(`displayed stranded ${a.stranded} < 95% of injected ${a.inj} with all exits closed`);
if (!(out.sabotageResid > 10)) fail('balance check cannot detect evacuees deleted in transit (self-check failed)');
const p = out.paused;
if (!(p.closedOcc > 0)) fail('paused-flood scenario had nobody on newly flooded roads (test is vacuous)');
if (p.after < p.before + p.closedOcc - 0.01) fail(`paused flood: stranded ${p.after} omits ${p.closedOcc} on newly closed roads`);
if (out.choke.levelUsed !== 6) fail('chokepoint scenario did not run at 6 ft');
if (!(out.choke.flooded > 0)) fail('6 ft run flooded no road cells (flood model broken?)');
if (!(out.choke.rows.length > 0)) fail('no chokepoints at 6 ft');
for (let i = 0; i < out.choke.rows.length; i++) {
  if (typeof out.choke.rows[i].jamSteps !== 'number') fail('chokepoint row lacks its ranking score');
  if (i && out.choke.rows[i].jamSteps > out.choke.rows[i - 1].jamSteps) fail('chokepoints not sorted by score');
}
if (!/jam cell-steps/.test(html)) fail('UI table does not show the ranking score column');
if (!/USGS 3DEP, OpenStreetMap, Miami-Dade GIS/.test(html)) fail('real-data caveat missing from the page');
if (/synthetic/i.test(html.replace(/synthetic terrain\)/g, ''))) console.warn('NOTE: the word "synthetic" still appears in the page');
console.log(ok ? 'PASS' : 'FAILED'); process.exit(ok ? 0 : 1);
