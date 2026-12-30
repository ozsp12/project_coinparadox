// Analytical models; conventions agree with src/curves.py.
export const TAU = Math.PI * 2;
export function gcd(a,b){while(b){[a,b]=[b,a%b]}return Math.abs(a)}
export function rational(tenths){const d=gcd(tenths,10);return {k:tenths/10,p:tenths/d,q:10/d,name:10/d===1?String(tenths/d):String(tenths/d)+'/'+String(10/d)}}
const irr={sqrt2:[Math.SQRT2,'√2'],sqrt3:[Math.sqrt(3),'√3'],phi:[(1+Math.sqrt(5))/2,'φ'],pi:[Math.PI,'π']};
export function ratioValue(kind,tenths){if(kind==='rational')return rational(tenths);const [k,name]=irr[kind];return {k,p:null,q:null,name}}
export function roulette(t,k,mode){const d=mode==='hypo'?k-1:k+1;return mode==='hypo'?[d*Math.cos(t)+Math.cos(d*t),d*Math.sin(t)-Math.sin(d*t)]:[d*Math.cos(t)-Math.cos(d*t),d*Math.sin(t)-Math.sin(d*t)]}
export function center(t,k,mode){const d=mode==='hypo'?k-1:k+1;return [d*Math.cos(t),d*Math.sin(t)]}
export function wheel(t,k,a){return [k*t+a*Math.sin(t),k+a*Math.cos(t)]}
export function radialBounds(k,mode){return mode==='hypo'?[Math.abs(k-2),k]:[k,k+2]}
export function slipFraction(k){return 1-1/k}

if(typeof document!=='undefined'){
const $=id=>document.getElementById(id);
const canvas=$('plot'),ctx=canvas.getContext('2d');
const ratio=$('ratio'),kind=$('kind'),turns=$('turns'),phase=$('phase');
const play=$('play'),reset=$('reset');
let mode='epi',playing=false,last=0,raf=0,progress=0,cache=null;
const ink='#182d3a',blue='#2a5770',red='#ad493e',light='#d4dcd9',green='#387766';
const fmt=(v,n=3)=>Number(v.toFixed(n)).toString();
function settings(){const k=ratioValue(mode==='wheel'?'rational':kind.value,Number(ratio.value));return {...k,turns:mode==='wheel'?1:k.q??Number(turns.value)}}
function stop(){playing=false;cancelAnimationFrame(raf);play.textContent='Play';last=0}
function updateControls(){
 const w=mode==='wheel',min=mode==='epi'?10:11;ratio.min=String(min);if(+ratio.value<min)ratio.value=String(min);
 $('kind-control').hidden=w;$('ratio-control').hidden=!w&&kind.value!=='rational';$('turns-control').hidden=w||kind.value==='rational';
 $('ratio-control').querySelector('.small span').textContent=String(min/10);
 $('figure').classList.toggle('wheel',w);
 const s=settings();
 $('ratio-value').textContent=s.name+(s.q!==1&&s.q!==null?' = '+fmt(s.k):'');
 $('turns-value').textContent=String(turns.value);
 $('caption').textContent=w?'Blue: outer cycloid. Red: inner curtate cycloid. The two circles share one centre.':'Red: trajectory of the marked point. Blue: fixed circle. Dashed line: centre orbit.';
 const rows=w?[['Inner radius r/R',fmt(1/s.k)],['Outer translation Δx/r',fmt(TAU*s.k)],['Slip per revolution Δs/r',fmt(TAU*(s.k-1))],['Slip velocity / centre velocity',fmt(slipFraction(s.k))]]:[['Radius ratio R/r',s.name],['Orbital revolutions',String(s.turns)],['Curve closure',s.q===null?'Not periodic':'Closed'],['Angular period',s.q===null?'None':(s.q===1?'2π':String(2*s.q)+'π')],['Radial bounds ρ/r',radialBounds(s.k,mode).map(v=>fmt(v)).join(' – ')]];
 $('metrics').replaceChildren(...rows.flatMap(([a,b])=>{const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=a;dd.textContent=b;return [dt,dd]}));
 $('interpretation').textContent=w?'Only the outer circle satisfies the no-slip constraint.':s.q===null?'Exact irrational ratio: the finite trace approximates an annular closure as the number of orbits increases.':`R/r = ${s.p}/${s.q}; both angular phases repeat after ${s.q} orbital revolution${s.q===1?'':'s'}.`;
 $('equations').innerHTML=w?'x<sub>a</sub> = Rθ + a sin θ<br>y<sub>a</sub> = R + a cos θ<br>v<sub>slip</sub> = (R − r)ω':mode==='epi'?'x = (R + r) cos θ − r cos[(R + r)θ/r]<br>y = (R + r) sin θ − r sin[(R + r)θ/r]':'x = (R − r) cos θ + r cos[(R − r)θ/r]<br>y = (R − r) sin θ − r sin[(R − r)θ/r]';
 $('convention').textContent=w?'θ is the positive clockwise angle; a = R or r. The floor lies at y = 0.':'The rolling radius is set to r = 1. The orbital angle θ is measured in radians.';
 $('explanation').textContent=w?'The common centre moves by 2πR per revolution. The inner point travels along a curtate cycloid, while the instantaneous lower tangency point slides at (R−r)ω.':mode==='epi'?'The external spin is (R+r)θ/r. Equal coins therefore rotate twice during one orbit. Rational ratios describe periodic paths; irrational ratios generate nonclosing trajectories dense in their radial annulus.':'The internal spin is opposite to the orbital direction, with magnitude (R−r)θ/r. At R/r=2 the hypocycloid degenerates to a diameter. For irrational ratios the closure is an annulus.';
 cache=null;draw();
}
function resize(){const rect=canvas.getBoundingClientRect(),dpr=Math.min(window.devicePixelRatio||1,2);const w=Math.max(1,Math.round(rect.width*dpr)),h=Math.max(1,Math.round(rect.height*dpr));if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}ctx.setTransform(dpr,0,0,dpr,0,0);return [w/dpr,h/dpr]}
function draw(){
 const [W,H]=resize(),s=settings(),frac=+phase.value/1000,theta=TAU*s.turns*frac;
 $('phase-value').textContent=Math.round(frac*100)+'%';
 ctx.clearRect(0,0,W,H);ctx.fillStyle='#fffefa';ctx.fillRect(0,0,W,H);
 let x0,y0,scale;
 const margin=32;
 if(mode==='wheel'){const xmax=TAU*s.k+s.k,xmin=-s.k;scale=Math.min((W-margin*2)/(xmax-xmin),(H-margin*2)/(2*s.k));x0=(W-scale*(xmax+xmin))/2;y0=(H+scale*2*s.k)/2;}
 else{const extent=mode==='hypo'?s.k:s.k+2;scale=(Math.min(W,H)-2*margin)/(2*extent*1.09);x0=W/2;y0=H/2}
 const pt=(x,y)=>[x0+x*scale,y0-y*scale];
 function line(a,b,color=light,width=1,dash=[]){ctx.beginPath();ctx.moveTo(...pt(...a));ctx.lineTo(...pt(...b));ctx.strokeStyle=color;ctx.lineWidth=width;ctx.setLineDash(dash);ctx.stroke();ctx.setLineDash([])}
 function circle(x,y,r,color,width=1,dash=[],fill=null){ctx.beginPath();ctx.arc(...pt(x,y),Math.max(0,r*scale),0,TAU);if(fill){ctx.fillStyle=fill;ctx.fill()}ctx.strokeStyle=color;ctx.lineWidth=width;ctx.setLineDash(dash);ctx.stroke();ctx.setLineDash([])}
 function dot(x,y,color){ctx.beginPath();ctx.arc(...pt(x,y),3.5,0,TAU);ctx.fillStyle=color;ctx.fill()}
 function trace(points,n,color,width){if(n<2)return;ctx.beginPath();ctx.moveTo(...pt(...points[0]));for(let i=1;i<n;i++)ctx.lineTo(...pt(...points[i]));ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke()}
 const key=[mode,s.k,s.turns].join('|');
 if(!cache||cache.key!==key){
  const n=Math.min(24000,Math.max(700,Math.ceil(s.turns*180*Math.max(1,s.k/3))));
  const samples=Array.from({length:n+1},(_,i)=>TAU*s.turns*i/n);
  cache={key,n,a:samples.map(t=>mode==='wheel'?wheel(t,s.k,s.k):roulette(t,s.k,mode)),b:mode==='wheel'?samples.map(t=>wheel(t,s.k,1)):null};
 }
 const count=Math.min(cache.n+1,Math.floor(frac*cache.n)+1);
 if(mode==='wheel'){
  const k=s.k,cx=k*theta;
  line([-k,0],[TAU*k+k,0],ink,1.5);line([0,k],[TAU*k,k],light,1,[4,5]);
  line([-k,k-1],[TAU*k+k,k-1],light,1,[3,5]);
  trace(cache.a,count,blue,1.8);trace(cache.b,count,red,1.8);
  circle(cx,k,k,blue,1.8);circle(cx,k,1,red,1.8);dot(cx,k,ink);
  for(const [a,col] of [[k,blue],[1,red]]){const p=wheel(theta,k,a);line([cx,k],p,col,1.2);dot(...p,col)}
  line([cx,k-1],[cx+Math.min(k,k-1),k-1],green,2);dot(cx,k-1,green);
 }else{
  const k=s.k,d=mode==='hypo'?k-1:k+1,extent=mode==='hypo'?k:k+2;
  line([-extent*1.08,0],[extent*1.08,0],light);line([0,-extent*1.08],[0,extent*1.08],light);
  circle(0,0,k,blue,1.5);circle(0,0,d,'#a4b3b5',1,[4,5]);
  if(s.q===null){const [lo,hi]=radialBounds(k,mode);if(lo>0)circle(0,0,lo,'#bac5c1',1,[2,5]);circle(0,0,hi,'#bac5c1',1,[2,5]);}
  trace(cache.a,count,red,1.5);
  const c=center(theta,k,mode),p=roulette(theta,k,mode);
  circle(...c,1,ink,1.7,[],'rgba(245,243,233,.28)');line(c,p,ink,1.2);dot(...c,ink);dot(...p,red);
 }
}
function tick(now){if(!playing)return;if(!last)last=now;const delta=Math.min(now-last,100);last=now;const duration=mode==='wheel'?6500:Math.min(20000,4500+settings().turns*650);
 progress=Math.min(1000,progress+1000*delta/duration);phase.value=String(Math.round(progress));draw();if(progress>=1000){stop();return}raf=requestAnimationFrame(tick)}
document.querySelectorAll('[data-mode]').forEach(button=>button.addEventListener('click',()=>{stop();mode=button.dataset.mode;document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));phase.value='1000';updateControls()}));
for(const input of [ratio,kind,turns])input.addEventListener('input',()=>{stop();phase.value='1000';updateControls()});
phase.addEventListener('input',()=>{stop();draw()});reset.addEventListener('click',()=>{stop();phase.value='0';draw()});
play.addEventListener('click',()=>{if(playing){stop();return}if(+phase.value>=1000)phase.value='0';progress=+phase.value;playing=true;play.textContent='Pause';last=0;raf=requestAnimationFrame(tick)});
new ResizeObserver(draw).observe(canvas);updateControls();
}
