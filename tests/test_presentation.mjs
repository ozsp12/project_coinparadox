import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const html = readFileSync(new URL('../docs/presentation.html', import.meta.url), 'utf8');
const script = html.split('<script>')[1].split('</script>')[0];
const definitions = script.slice(0, script.indexOf("$('prev').onclick"));
assert.ok(definitions.length > 0);

function harness(mode='native') {
  const nodes = new Map();
  const element = () => {
    const classes = new Set(), attributes = new Map();
    return {
      classList: { toggle: (k, v) => v ? classes.add(k) : classes.delete(k),
        remove: k => classes.delete(k), contains: k => classes.has(k) },
      setAttribute: (k,v) => attributes.set(k,v),
      getAttribute: k => attributes.get(k) ?? null,
      style: {}, dataset: {}, clientWidth: 1600, clientHeight: 900, hidden:true,
    };
  };
  const document = { body:element(), documentElement:element(), fullscreenElement:null,
    getElementById(id) { if(!nodes.has(id)) nodes.set(id,element());return nodes.get(id); } };
  if (mode==='native') document.documentElement.requestFullscreen = async () => {document.fullscreenElement=document.documentElement;};
  if (mode==='reject') document.documentElement.requestFullscreen = async () => {throw new Error('Denied');};
  if (mode==='resolved-no-entry') document.documentElement.requestFullscreen = async () => {};
  document.exitFullscreen=async () => {document.fullscreenElement=null;};
  const scope=vm.createContext({document,performance,clearTimeout:()=>{},
    setTimeout:(cb,delay)=>{if(delay===300)cb();return 1;},getComputedStyle:()=>({paddingBottom:'0'})});
  vm.runInContext(definitions,scope);
  return { run: expression=>vm.runInContext(expression,scope),document,node:id=>document.getElementById(id) };
}
test('R and theta stay separated throughout the rolling-condition scene', () => {
  const {run}=harness();
  for(let i=0;i<=720;i++){
    const p=run(`derivationLabels(410,310,115,2*Math.PI*${i}/720)`);
    const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
    assert.ok(distance(p.radius,p.theta)>30, `R / theta at sample ${i}`);
    assert.ok(distance(p.origin,p.theta)>26, `O / theta at sample ${i}`);
    assert.ok(distance(p.origin,[410,310]) < 18, "origin label stays inside the angular arc");
    assert.ok(p.phase>=0 && p.phase<=2*Math.PI);
  }
});
test('native fullscreen enters and exits with truthful state',async()=>{
  const {run,document,node}=harness();
  await run('fullscreen()');
  assert.equal(document.body.dataset.fullscreenMode,'native');
  assert.equal(node('fullscreen').getAttribute('aria-pressed'),'true');
  await run('fullscreen()');
  assert.equal(document.body.dataset.fullscreenMode,'window');
  assert.equal(node('fullscreen').getAttribute('aria-pressed'),'false');
});
for(const mode of ['reject','missing','resolved-no-entry']){
  test(`fullscreen fallback: ${mode}, exit with F and Esc`,async()=>{
    const {run,document,node}=harness(mode);
    await run('fullscreen()');
    assert.equal(document.body.dataset.fullscreenMode,'expanded');
    assert.ok(document.body.classList.contains('expanded'));
    assert.equal(node('fullscreenStatus').hidden,false);
    assert.match(node('fullscreenStatus').textContent,/Modo expandido ativo/);
    await run('fullscreen()');
    assert.equal(document.body.dataset.fullscreenMode,'window');
    await run('fullscreen()');
    run('closeOverlay()');
    assert.equal(document.body.dataset.fullscreenMode,'window');
    assert.equal(document.body.classList.contains('expanded'),false);
  });
}
test('H exits fallback and restores the previous recording control state',async()=>{
  const {run,document}=harness('reject');
  await run('fullscreen()');
  run('clean()');
  assert.equal(document.body.dataset.fullscreenMode,'window');
  assert.equal(document.body.classList.contains('clean'),false);
  run('clean()');
  assert.equal(document.body.classList.contains('clean'),true);
  await run('fullscreen()');
  run('clean()');
  assert.equal(document.body.dataset.fullscreenMode,'window');
  assert.equal(document.body.classList.contains('clean'),false);
});
test('expanded exit restores state and language remains coherent',async()=>{
  const {run,document,node}=harness('missing');
  run("state.lang='en'");
  await run('fullscreen()');
  assert.match(node('fullscreenStatus').textContent,/Expanded mode active/);
  assert.equal(node('expandedExit').textContent,'Exit (F)');
  run('setExpanded(false)');
  assert.equal(document.body.dataset.fullscreenMode,'window');
  assert.equal(node('fullscreenStatus').hidden,true);
});
