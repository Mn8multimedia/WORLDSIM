import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const html = readFileSync(resolve(process.env.SIM_HTML || 'evac/index.html'), 'utf8');
const script = html.match(/<script>([\s\S]*)<\/script>/)[1];
const elements = new Map();
const defaults = {lvl: '3', inflow: '0.08', f: '0.02', k: '2', cameraSelect: 'tuttle'};
globalThis.document = {
  getElementById(id) {
    if (!elements.has(id)) {
      elements.set(id, {
        value: defaults[id] || '',
        textContent: '',
        innerHTML: '',
        getContext: () => ({
          createImageData: (w, h) => ({data: new Uint8ClampedArray(w*h*4)}),
          putImageData() {}
        })
      });
    }
    return elements.get(id);
  }
};
globalThis.requestAnimationFrame = () => {};
globalThis.fetch = async () => ({
  ok: true,
  json: async () => ({
    fetched: '2026-12-12 14:00:00',
    closures: [
      {road: 'Florida Turnpike', note: 'Fixture'},
      {road: 'Unlisted street', note: 'Fixture'}
    ],
    water_above_normal_ft: 2
  })
});
const fixture = `;(async()=>{
  const drill=$('worldsimPreset').onclick();
  const residual=injected-evacuated-stranded-roadIdx.reduce((sum,i)=>sum+B[i],0);
  const origins=originAccess();
  const selectedView=mapView===miamiView;
  const closedRoads=[...activeClosures];
  const cutSizes=Object.fromEntries(Object.entries(CLOSURES).map(([id,cut])=>[id,cut.cells.length]));
  const cutCellsClosed=[...activeClosures].every(id=>CLOSURES[id].cells.every(i=>!open[i]&&cap[i]===0));
  const drillInflow=$('inflow').value;
  const drillWater=$('lvl').value;
  const reported=renderReportedClosures([{road:'Florida Turnpike',note:'Fixture'}, {road:'Unlisted street',note:'Fixture'}]);
  await loadLive();
  const brief=$('live').innerHTML;
  $('clearClosures').onclick();
  const restored=originAccess();
  $('trafficNotice').onclick({target:{closest:()=>({dataset:{cut:'turnpike'}})}});
  const noticeTested=activeClosures.has('turnpike')&&mapView===regionalView;
  $('cameraRefresh').onclick();
  const camera=$('cameraFrame').src;
  $('cameraFrame').onerror();
  const cameraFallback=$('cameraStatus').textContent;
  return {drill,residual,origins,selectedView,closedRoads,cutSizes,cutCellsClosed,drillInflow,drillWater,
    reported,brief,restored,noticeTested,camera,cameraFallback};
})()`;
const result = await (0, eval)(script + fixture);
assert.ok(Object.values(result.cutSizes).every(count => count > 0), 'Every closure must cover at least one road cell');
assert.equal(result.cutCellsClosed, true);
assert.equal(result.drillWater, 6);
assert.equal(result.drillInflow, '0.12');
assert.equal(result.selectedView, true);
assert.deepEqual(result.closedRoads, ['tuttle', 'rickenbacker']);
assert.equal(result.origins.find(origin => origin.name === 'Key Biscayne').exit, null);
assert.ok(result.restored.find(origin => origin.name === 'Key Biscayne').exit);
assert.ok(result.drill.selected.stranded > result.drill.baseline.stranded);
assert.ok(result.drill.selected.access < result.drill.baseline.access);
assert.ok(Math.abs(result.residual) < 0.01);
assert.match(result.reported, /data-cut="turnpike"/);
assert.equal((result.reported.match(/data-cut=/g) || []).length, 1);
assert.equal(result.noticeTested, true);
assert.match(result.camera, /^https:\/\/fl511\.com\/map\/Cctv\/404\?t=\d+$/);
assert.match(result.cameraFallback, /unavailable here/);
if (process.env.SIM_HTML) {
  assert.match(result.brief, /Published snapshot/);
  assert.doesNotMatch(html, /\/api\/live/);
} else {
  assert.match(result.brief, /Retrieved/);
}
console.log('WorldSim closure drill', {
  baseline: {clearance: result.drill.baseline.clearance, stranded: result.drill.baseline.stranded, originsWithExit: result.drill.baseline.access},
  selected: {clearance: result.drill.selected.clearance, stranded: result.drill.selected.stranded, originsWithExit: result.drill.selected.access},
  massResidual: result.residual
});
console.log('PASS');
