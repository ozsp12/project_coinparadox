import {test} from 'node:test';
import assert from 'node:assert/strict';
import {TAU,rational,ratioValue,roulette,center,wheel,radialBounds,slipFraction} from '../docs/lab.mjs';
const near=(a,b,eps=1e-10)=>assert.ok(Math.abs(a-b)<eps,`${a} ≠ ${b}`);
test('rational ratio is reduced exactly and both roulettes close',()=>{
 for(const v of [11,15,21,30,58,80]){
  const {k,p,q}=rational(v);near(p/q,k);
  for(const mode of ['epi','hypo']){
   const a=roulette(0,k,mode),b=roulette(TAU*q,k,mode);near(a[0],b[0]);near(a[1],b[1]);
  }
 }
});
test('noninteger rational example does not close on the first orbit',()=>{
 const k=2.5;assert.ok(Math.hypot(...roulette(TAU,k,'epi').map((v,i)=>v-roulette(0,k,'epi')[i]))>1);
});
test('material point remains on the rolling circle',()=>{
 for(const mode of ['epi','hypo'])for(const t of [0,.4,1,3,6]){
  const p=roulette(t,3,mode),c=center(t,3,mode);near(Math.hypot(p[0]-c[0],p[1]-c[1]),1);
 }
});
test('hypocycloid at ratio 2 degenerates to a line',()=>{
 for(const t of [0,.4,1,3,6])near(roulette(t,2,'hypo')[1],0);
});
test('irrational selections are not labelled rational, radial bounds hold',()=>{
 for(const kind of ['sqrt2','sqrt3','phi','pi']){
  const {k,q}=ratioValue(kind,30);assert.equal(q,null);
  for(const mode of ['epi','hypo']){
   const [lo,hi]=radialBounds(k,mode);
   for(let i=0;i<500;i++){const r=Math.hypot(...roulette(i*.11,k,mode));assert.ok(r>=lo-1e-10&&r<=hi+1e-10)}
  }
 }
});
test('Aristotle wheel shares translation and has nonzero relative slip',()=>{
 const k=3;for(const a of [1,k])near(wheel(TAU,k,a)[0]-wheel(0,k,a)[0],TAU*k);
 near(slipFraction(k),2/3);near(wheel(Math.PI,k,k)[1],0);
});
