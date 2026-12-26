// Shared drawing kit. Every picture depends only on the time t, so any frame can be drawn on its own.
const W=1920,H=1080,cv=document.getElementById('c'),g=cv.getContext('2d');let P,C;const PARTS={};
const clamp=x=>Math.max(0,Math.min(1,x)),ease=x=>{x=clamp(x);return x*x*x*(x*(6*x-15)+10)};
const ramp=(t,a,d=1.2)=>ease((t-a)/d);                         // 0 → 1, starting at a
const show=(t,a,b,d=1.0)=>Math.min(ramp(t,a,d),1-ramp(t,b,d)); // fades in at a, out from b
const mix=(a,b,k)=>a+(b-a)*k;
const rnd=s=>{let x=s;return()=>{x=(x*1664525+1013904223)>>>0;return x/4294967296}};
function hex(h,a){const n=parseInt(h.slice(1),16);return `rgba(${n>>16},${n>>8&255},${n&255},${a})`}
let sky,stars;
function init(d){P=d;C=d.colors;const r=rnd(7);sky=new OffscreenCanvas(W,H);const s=sky.getContext('2d');
  let q=s.createLinearGradient(0,0,0,H);q.addColorStop(0,'#070d24');q.addColorStop(.6,C.night);q.addColorStop(1,C.night2);s.fillStyle=q;s.fillRect(0,0,W,H);
  const im=s.getImageData(0,0,W,H);for(let i=0;i<im.data.length;i+=4){const n=(r()-.5)*2.4;for(let k=0;k<3;k++)im.data[i+k]+=n+.5}s.putImageData(im,0,0); // fine grain stops banding
  stars=[...Array(420)].map(()=>({x:r()*(W+80)-40,y:Math.pow(r(),1.25)*900,m:.6+r()*r()*2,a:.3+r()*.6,p:r()*6.28,w:.25+r()*.45,d:r(),z:.3+r()*.7}))}
// quiet = [cx,cy,rx,ry]: an oval where stars are dimmed so they never sit on text
function backdrop(t,k=1,quiet){g.globalAlpha=1;g.drawImage(sky,0,0);for(const s of stars){const a=k*ramp(t,s.d*3.2,2)*s.a*(.8+.2*Math.sin(t*s.w*2+s.p));if(a<.01)continue;
  const x=((s.x-t*2.2*s.z)%(W+80)+W+80)%(W+80)-40,q=quiet?Math.hypot((x-quiet[0])/quiet[2],(s.y-quiet[1])/quiet[3]):9;g.globalAlpha=a*(.12+.88*ease((q-.8)*4));g.fillStyle=s.d>.8?'#ffe9bd':'#dfe8ff';g.beginPath();g.arc(x,s.y,s.m,0,7);g.fill()}g.globalAlpha=1}
function text(s,x,y,o={}){const{size=48,font='Inter',color=C.text,a=1,w=400,align='center',rtl=false,glow=0,max=1720,track=0,halo=0}=o;if(a<=.002)return;g.save();g.globalAlpha=a;g.direction=rtl?'rtl':'ltr';g.textAlign=align;g.textBaseline='alphabetic';g.letterSpacing=track+'px';
  let z=size;g.font=`${w} ${z}px ${font}`;const m=g.measureText(s).width;if(m>max){z=z*max/m;g.font=`${w} ${z}px ${font}`}
  if(halo){g.strokeStyle=C.night;g.lineWidth=halo;g.lineJoin='round';g.strokeText(s,x,y)}if(glow){g.shadowColor=hex(C.gold,.55);g.shadowBlur=glow}g.fillStyle=color;g.fillText(s,x,y);g.restore()}
function glow(x,y,r,color,a){if(a<=.002)return;const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,hex(color,a));q.addColorStop(.35,hex(color,a*.35));q.addColorStop(1,hex(color,0));g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r)}
// draws the first k (0..1) of a list of points
function trace(pts,k,color,w,a=1,gl=0){if(k<=0||a<=.002)return null;const L=[0];for(let i=1;i<pts.length;i++)L.push(L[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));const e=L.at(-1)*k;
  g.save();g.globalAlpha=a;g.strokeStyle=color;g.lineWidth=w;g.lineCap=g.lineJoin='round';if(gl){g.shadowColor=color;g.shadowBlur=gl}g.beginPath();g.moveTo(...pts[0]);let p=pts[0];
  for(let i=1;i<pts.length;i++){if(L[i]<=e){g.lineTo(...pts[i]);p=pts[i]}else{const f=(e-L[i-1])/(L[i]-L[i-1]);p=[mix(pts[i-1][0],pts[i][0],f),mix(pts[i-1][1],pts[i][1],f)];g.lineTo(...p);break}}g.stroke();g.restore();return p}
const bez=(p0,p1,p2,p3,n=90)=>[...Array(n+1)].map((_,i)=>{const t=i/n,u=1-t;return[0,1].map(k=>u*u*u*p0[k]+3*u*u*t*p1[k]+3*u*t*t*p2[k]+t*t*t*p3[k])});
const oval=(cx,cy,rx,ry,n=160)=>[...Array(n+1)].map((_,i)=>{const a=Math.PI*(1+i/n);return[cx+rx*Math.cos(a),cy+ry*Math.sin(a)]});
function poly(pts,fill,stroke,w=2){g.beginPath();pts.forEach((p,i)=>i?g.lineTo(...p):g.moveTo(...p));g.closePath();if(fill){g.fillStyle=fill;g.fill()}if(stroke){g.strokeStyle=stroke;g.lineWidth=w;g.lineJoin='round';g.stroke()}}
function kaaba(x,y,s,a){if(a<=.002)return;g.save();g.globalAlpha=a;g.translate(x,y);g.scale(s,s);
  // corner view: front edge at 0, two walls, flat roof
  const h=150,L=-92,R=70,dl=-22,dr=-30;const wall=(e,d,f)=>poly([[0,0],[e,d],[e,d-h],[0,-h]],f,hex(C.gold,.55),1.6);
  wall(L,dl,'#11131c');wall(R,dr,'#080a12');poly([[0,-h],[L,dl-h],[L+R,dl+dr-h],[R,dr-h]],'#232737',hex(C.gold,.55),1.6);
  const band=(e,d,y0,y1)=>poly([[0,-h+y0],[e,d-h+y0],[e,d-h+y1],[0,-h+y1]],C.gold);band(L,dl,34,48);band(R,dr,34,48);
  const at=(u,v)=>[L*u,dl*u-v];poly([at(.2,14),at(.42,14),at(.42,78),at(.2,78)],C.gold);poly([at(.24,18),at(.38,18),at(.38,74),at(.24,74)],'#a8823a');
  g.restore()}
function aqsa(x,y,s,a){if(a<=.002)return;g.save();g.globalAlpha=a;g.translate(x,y);g.scale(s,s);const l=hex(C.gold,.75),f='#1b2a58';
  // al-Qibli mosque: grey lead dome, gable, seven-arched porch
  g.lineWidth=1.8;g.strokeStyle=l;g.fillStyle='#8b93a8';g.beginPath();g.moveTo(-34,-92);g.bezierCurveTo(-46,-128,-20,-150,0,-160);g.bezierCurveTo(20,-150,46,-128,34,-92);g.closePath();g.fill();g.stroke();
  g.beginPath();g.moveTo(0,-160);g.lineTo(0,-176);g.stroke();
  poly([[-36,-92],[36,-92],[36,-76],[-36,-76]],f,l,1.8);poly([[-58,-62],[0,-80],[58,-62],[58,0],[-58,0]],f,l,1.8);poly([[-122,-52],[122,-52],[122,0],[-122,0]],f,l,1.8);
  for(let i=-3;i<=3;i++){const w=i?12:15,h=i?34:40,c=i*34;g.fillStyle='#0a1029';g.beginPath();g.moveTo(c-w,0);g.lineTo(c-w,-h+12);g.quadraticCurveTo(c-w,-h+2,c,-h-3);g.quadraticCurveTo(c+w,-h+2,c+w,-h+12);g.lineTo(c+w,0);g.closePath();g.fill();g.stroke()}
  g.restore()}
function chip(s,x,y,color,a){if(a<=.002)return;g.save();g.globalAlpha=a;g.font='600 36px Inter';const w=g.measureText(s).width+96;g.fillStyle=hex(C.night,.9);g.strokeStyle=color;g.lineWidth=2.5;g.beginPath();g.roundRect(x-w/2,y-36,w,72,12);g.fill();g.stroke();g.fillStyle=color;g.beginPath();g.arc(x-w/2+34,y,8,0,7);g.fill();g.restore();text(s,x+14,y+13,{size:36,w:600,a})}
function subtitles(t){for(const s of P.scenes)for(const u of s.subs)if(t>=u.s-.05&&t<u.e){const a=Math.min(clamp((t-u.s+.05)/.2),clamp((u.e-t)/.2));text(u.en,W/2,972,{size:44,a});text(u.bn,W/2,1036,{size:44,font:'Bengali',w:500,color:'#a9e2dc',a})}}
async function boot(d){const s=document.createElement('script');s.src=`parts/p${String(d.n).padStart(2,'0')}.js`;await new Promise((r,j)=>{s.onload=r;s.onerror=j;document.body.append(s)});
  await Promise.all([...document.fonts].map(f=>f.load()));init(d)}
function frame(i){const t=i/P.fps;g.setTransform(1,0,0,1,0,0);PARTS[P.n](t,P.scenes);subtitles(t);const e=P.frames/P.fps,k=P.n===1?ramp(t,0,1.2):1;if(k<1){g.fillStyle=`rgba(4,8,24,${1-k})`;g.fillRect(0,0,W,H)}}
async function shot(i,q=.96){frame(i);const b=await new Promise(r=>cv.toBlob(r,'image/jpeg',q));return await new Promise(r=>{const f=new FileReader;f.onload=()=>r(f.result.split(',')[1]);f.readAsDataURL(b)})}
