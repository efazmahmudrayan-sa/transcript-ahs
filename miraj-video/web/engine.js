// Shared drawing kit. Every picture depends only on the time t, so any frame can be drawn on its own.
const W=1920,H=1080,cv=document.getElementById('c'),TAU=Math.PI*2;let g=cv.getContext('2d',{willReadFrequently:false});
const PARTS={};let P,GA=1,blurDone=false;
const GOLD='#f0c674',PALE='#ffe9b8',TEAL='#4fd6cb',BLUE='#7fb2ff',INK='#f6f3ea',DIM='#a9b6d6',DEEP='#050a1c';
const clamp=x=>Math.max(0,Math.min(1,x)),ease=x=>{x=clamp(x);return x*x*x*(x*(6*x-15)+10)},out3=x=>1-Math.pow(1-clamp(x),3);
const PACE=1.35,ramp=(t,a,d=1.2)=>ease((t-a)*PACE/d),show=(t,a,b,d=1)=>Math.min(ramp(t,a,d),1-ramp(t,b,d)),mix=(a,b,k)=>a+(b-a)*k;
const lcg=s=>{let x=s>>>0;return()=>{x=(x*1664525+1013904223)>>>0;return x/4294967296}};
const rnd=s=>{let x=Math.imul(s+77^s<<13,2654435761)>>>0;x=Math.imul(x^x>>>15,2246822519)>>>0;x=(x^x>>>13)>>>0;return()=>{x=(x*1664525+1013904223)>>>0;return x/4294967296}};
const hx={};function rgba(h,a){const n=hx[h]??=parseInt(h.slice(1),16);return `rgba(${n>>16},${n>>8&255},${n&255},${Math.max(0,a)})`}
const al=a=>g.globalAlpha=clamp(a*GA);
const mk=(w,h)=>{const c=new OffscreenCanvas(w,h);return[c,c.getContext('2d')]};
// ---------- noise and sky
const perm=(()=>{const r=lcg(99),p=[...Array(256).keys()];for(let i=255;i;i--){const j=r()*(i+1)|0;[p[i],p[j]]=[p[j],p[i]]}return Uint8Array.from([...p,...p])})();
function vn(x,y){const X=Math.floor(x),Y=Math.floor(y);let u=x-X,v=y-Y;u=u*u*(3-2*u);v=v*v*(3-2*v);const a=perm[(X&255)+perm[Y&255]],b=perm[(X+1&255)+perm[Y&255]],c=perm[(X&255)+perm[Y+1&255]],d=perm[(X+1&255)+perm[Y+1&255]];return((a+(b-a)*u)*(1-v)+(c+(d-c)*u)*v)/255}
function fbm(x,y,o=5){let s=0,a=.5;for(let i=0;i<o;i++){s+=a*vn(x,y);x=x*2.03+17.1;y=y*2.03+9.2;a*=.5}return s}
const NEB={},PAL={blue:[[4,8,24],[18,44,104],[40,120,160],[214,170,96],3],teal:[[3,10,22],[10,56,84],[44,150,150],[190,210,180],41],gold:[[7,8,20],[38,40,88],[150,104,58],[255,214,140],77],deep:[[2,5,16],[10,24,62],[26,66,110],[120,150,190],120]};
function nebula(v){if(NEB[v])return NEB[v];const [b0,c1,c2,c3,s]=PAL[v],w=1200,h=675,[c,x]=mk(w,h),im=x.createImageData(w,h),d=im.data;
  for(let j=0,i=0;j<h;j++)for(let k=0;k<w;k++,i+=4){const X=k/250+s,Y=j/190+s*.7,q=fbm(X*1.3,Y*1.3,4),r=fbm(X+1.7*q+1.7,Y+1.7*q+8.3,4);let f=fbm(X*1.6+1.5*r,Y*1.6+1.5*q,7);const dk=clamp((fbm(X*2.6+9,Y*2.6-r,6)-.36)*3.2);
    const band=Math.exp(-Math.pow((j/h-.5+.55*(k/w-.5)*.9)/.42,2));let m=Math.pow(clamp((f-.24)*2.0),1.5)*(.22+.85*band)*(.35+.65*dk),n=Math.pow(clamp((r-.36)*2.6),1.6)*band*m,z=Math.pow(clamp((f-.46)*3.2),1.8)*band*band*dk;
    for(let e=0;e<3;e++)d[i+e]=b0[e]+c1[e]*m*1.25+c2[e]*n*1.5+c3[e]*z*.8;d[i+3]=255}
  x.putImageData(im,0,0);return NEB[v]=c}
const SP={};function sprite(c){if(SP[c])return SP[c];const [s,x]=mk(128,128),q=x.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,rgba(c,1));q.addColorStop(.12,rgba(c,.75));q.addColorStop(.3,rgba(c,.24));q.addColorStop(.6,rgba(c,.06));q.addColorStop(1,rgba(c,0));x.fillStyle=q;x.fillRect(0,0,128,128);return SP[c]=s}
function glow(x,y,r,c,a){if(a*GA<.004||!isFinite(x))return;const o=g.globalCompositeOperation;g.globalCompositeOperation='lighter';al(a);g.drawImage(sprite(c),x-r,y-r,2*r,2*r);g.globalCompositeOperation=o}
let ST,VIG,GRAIN;
function init(d){P=d;const r=rnd(7);ST=[...Array(620)].map(()=>[(r()-.5)*44,(r()-.5)*26,r()*30,r(),r()*TAU,.4+r()*1.2]);
  let x;[VIG,x]=mk(480,270);const q=x.createRadialGradient(240,125,90,240,135,300);q.addColorStop(0,'rgba(2,4,14,0)');q.addColorStop(1,'rgba(2,4,14,.42)');x.fillStyle=q;x.fillRect(0,0,480,270);
  [GRAIN,x]=mk(W,H);const im=x.createImageData(W,H);for(let i=0;i<im.data.length;i+=4){const n=r()*255|0;im.data[i]=im.data[i+1]=im.data[i+2]=n;im.data[i+3]=9}x.putImageData(im,0,0)}
// v: nebula colour, sp: forward speed through the stars
function bg(t,{v='blue',sp=.25,k=1,stars=1,dx=0,dy=0,z=1}={}){g.globalCompositeOperation='source-over';g.globalAlpha=1;g.fillStyle=DEEP;g.fillRect(0,0,W,H);const s=(1.16+.04*Math.sin(t*.045))*z,w=W*s,h=H*s;dx=Math.max(-75,Math.min(75,dx));dy=Math.max(-30,Math.min(30,dy));g.globalAlpha=k;g.imageSmoothingQuality='high';g.drawImage(nebula(v),(W-w)/2+26*Math.sin(t*.11)+dx,(H-h)/2+16*Math.cos(t*.09)+dy,w,h);
  if(stars)for(const s of ST){const z=((s[2]-t*sp*2)%30+30)%30+.6,x=W/2+s[0]/z*620+dx*2/z,y=H/2+s[1]/z*620+dy*2/z;if(x<-20||x>W+20||y<-20||y>H+20)continue;const f=clamp((30-z)/6)*clamp((z-.6)/1.5),a=stars*f*(.35+.65*s[3])*(.8+.2*Math.sin(t*s[5]+s[4])),q=(.9+s[3]*2.2)*Math.min(4,3.2/Math.sqrt(z));if(q>3.4)glow(x,y,q*2.6,s[3]>.75?PALE:'#cfe0ff',a);else{g.globalAlpha=a;g.fillStyle=s[3]>.75?PALE:'#cfe0ff';g.beginPath();g.arc(x,y,q*.55,0,TAU);g.fill()}}g.globalAlpha=1;g.drawImage(VIG,0,0,W,H)}
// ---------- bloom, glass, finish
const [BC,bx]=mk(480,270),[B2,b2]=mk(480,270);
function blurred(){if(!blurDone){b2.filter='blur(9px)';b2.globalAlpha=1;b2.drawImage(cv,-8,-8,496,286);b2.filter='none';blurDone=true}return B2}
function finish(){g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';bx.filter='brightness(.92) contrast(1.75) blur(5px)';bx.drawImage(cv,0,0,480,270);bx.filter='none';g.globalCompositeOperation='screen';g.globalAlpha=.5;g.drawImage(BC,0,0,W,H);g.globalCompositeOperation='source-over'}
function rr(x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
function glass(x,y,w,h,a,{r=26,c=TEAL,lit=0}={}){if(a*GA<.004)return;const b=blurred();g.save();al(a);rr(x,y,w,h,r);g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=50;g.shadowOffsetY=18;g.fillStyle='#0a1430';g.fill();g.shadowColor='transparent';g.clip();g.drawImage(b,0,0,W,H);
  let q=g.createLinearGradient(x,y,x+w*.6,y+h);q.addColorStop(0,'rgba(160,195,255,.17)');q.addColorStop(.5,'rgba(90,120,190,.09)');q.addColorStop(1,'rgba(20,34,80,.22)');g.fillStyle=q;g.fillRect(x,y,w,h);
  if(lit){q=g.createRadialGradient(x+w/2,y+h,0,x+w/2,y+h,Math.max(w,h)*.9);q.addColorStop(0,rgba(c,.30*lit));q.addColorStop(1,rgba(c,0));g.fillStyle=q;g.fillRect(x,y,w,h)}g.restore();
  g.save();al(a);q=g.createLinearGradient(x,y,x+w,y+h);q.addColorStop(0,rgba('#ffffff',.55));q.addColorStop(.35,rgba(c,.25+.4*lit));q.addColorStop(1,rgba(c,.15+.6*lit));g.strokeStyle=q;g.lineWidth=1.6;rr(x+.8,y+.8,w-1.6,h-1.6,r);g.stroke();g.restore()}
// ---------- type
function T(s,x,y,o={}){const{size=48,font='Manrope',color=INK,a=1,w=500,align='center',rtl=false,max=1700,track=0,grad=0,sh=0}=o;if(a*GA<.004)return 0;g.save();al(a);g.direction=rtl?'rtl':'ltr';g.textAlign=align;g.textBaseline='alphabetic';
  const f=z=>{g.font=`${w} ${z}px ${font}, Honorific, Manrope, AmiriAr`;g.letterSpacing=track*z+'px'};let z=size;f(z);let m=g.measureText(s).width;if(m>max){z*=max/m;f(z);m=max}
  if(grad){const q=g.createLinearGradient(0,y-z*.9,0,y+z*.25);q.addColorStop(0,'#fff6dc');q.addColorStop(.55,GOLD);q.addColorStop(1,'#b98a3c');g.fillStyle=q}else g.fillStyle=color;if(sh){g.shadowColor='rgba(3,7,22,.9)';g.shadowBlur=sh}g.fillText(s,x,y);g.restore();return m}
// words arrive one after another, starting at t0
function K(s,x,y,t,t0,o={}){if(t<t0)return;const{size=48,font='Manrope',w=500,align='center',max=1700,track=0,step=.08}=o;g.save();let z=size;const f=z=>{g.font=`${w} ${z}px ${font}, Honorific, Manrope`;g.letterSpacing=track*z+'px'};f(z);let m=g.measureText(s).width;if(m>max){z*=max/m;f(z);m=max}
  const L=align==='left'?x:align==='right'?x-m:x-m/2,ws=s.split(' ');let pre='';const pos=ws.map(k=>{const p=g.measureText(pre).width;pre+=k+' ';return p});g.restore();ws.forEach((k,i)=>{const e=out3((t-t0-i*step)/.65);T(k,L+pos[i],y+(1-e)*z*.55,{...o,size:z,align:'left',a:(o.a??1)*clamp(e*1.1),max:9999})})}
// right-to-left script is wiped in so its joined letters are never broken
function AR(s,x,y,t,t0,o={}){const e=ease((t-t0)*PACE/(o.d||1.5));if(e<=0)return;const z=o.size||80,sz=2.4*z;g.save();g.font=`${o.w||400} ${z}px ${o.font||'AmiriAr'}`;const m=Math.min(g.measureText(s).width,o.max||1700)+z,R=o.align==='right'?x+z/2:o.align==='left'?x-z/2+m:x+m/2,L=R-m*1.04*e;g.beginPath();g.rect(L,y-sz,R-L+20,sz*2);g.clip();T(s,x,y,{font:'AmiriAr',rtl:true,...o,a:(o.a??1)*clamp(e*1.6)});g.restore();if(e<1&&!o.noGlint)glow(L,y-z*.3,z*.9,PALE,.5*Math.sin(e*Math.PI))}
const UR=(s,x,y,t,t0,o={})=>AR(s,x,y,t,t0,{font:'Nastaliq',color:'#9fe6de',size:40,noGlint:1,...o});
function pill(s,x,y,a,{c=TEAL,size=30,align='center'}={}){if(a*GA<.004)return;g.save();g.font=`500 ${size}px Manrope, Honorific`;const w=g.measureText(s).width+size*2.2,h=size*2;g.restore();const X=align==='left'?x:x-w/2;glass(X,y-h/2,w,h,a,{r:h/2,c,lit:.35});al(a);g.fillStyle=c;g.beginPath();g.arc(X+size*.75,y,size*.16,0,TAU);g.fill();T(s,X+size*1.25,y+size*.35,{size,align:'left',a});return w}
// ---------- lines
function pl(pts,{c=GOLD,w=2,a=1,k=1,close=false,fill}={}){if(a*GA<.004||k<=0||pts.length<2)return pts[0];g.save();g.lineCap=g.lineJoin='round';al(a);let last=pts[0];g.beginPath();g.moveTo(pts[0][0],pts[0][1]);
  if(k>=1){for(let i=1;i<pts.length;i++)g.lineTo(pts[i][0],pts[i][1]);last=pts.at(-1);if(close)g.closePath()}else{let S=0;const L=[0];for(let i=1;i<pts.length;i++)L.push(S+=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));const e=S*k;for(let i=1;i<pts.length;i++){if(L[i]<=e){g.lineTo(pts[i][0],pts[i][1]);last=pts[i]}else{const f=(e-L[i-1])/(L[i]-L[i-1]||1);last=[mix(pts[i-1][0],pts[i][0],f),mix(pts[i-1][1],pts[i][1],f)];g.lineTo(...last);break}}}
  if(fill){g.fillStyle=fill;g.fill()}if(c&&w){g.strokeStyle=c;g.lineWidth=w;g.stroke()}g.restore();return last}
function neon(pts,o={}){const a=o.a??1,w=o.w??3,c=o.c??GOLD;g.save();g.globalCompositeOperation='lighter';pl(pts,{...o,c,w:w*5,a:a*.10});pl(pts,{...o,c,w:w*2.2,a:a*.22});const e=pl(pts,{...o,c,w,a});g.restore();if((o.k??1)>0&&(o.k??1)<1){glow(e[0],e[1],w*16,PALE,.9*a);glow(e[0],e[1],w*4,'#ffffff',a)}return e}
const bez=(p0,p1,p2,p3,n=70)=>[...Array(n+1)].map((_,i)=>{const t=i/n,u=1-t;return p0.map((_,k)=>u*u*u*p0[k]+3*u*u*t*p1[k]+3*u*t*t*p2[k]+t*t*t*p3[k])});
const circ=(x,y,r,n=80,a0=0,a1=TAU,sy=1)=>[...Array(n+1)].map((_,i)=>{const a=a0+(a1-a0)*i/n;return[x+r*Math.cos(a),y+r*sy*Math.sin(a)]});
// eight-, ten- or twelve-fold star pattern
function rosette(x,y,R,{n=12,rot=0,c=GOLD,a=1,w=1.6,k=1}={}){const p=(r,i,o=0)=>{const q=rot+(i+o)*TAU/n;return[x+r*Math.cos(q),y+r*Math.sin(q)]};const m=n>8?5:3;for(let i=0;i<n;i++)pl([p(R,i),p(R,i+m)],{c,w,a:a*.75,k});for(let i=0;i<n;i++){pl([p(R*.98,i),p(R*1.16,i,.5),p(R*.98,i+1)],{c,w,a:a*.55,k});pl([p(R*.42,i),p(R*.24,i,.5),p(R*.42,i+1)],{c,w,a:a*.6,k})}pl(circ(x,y,R*1.2),{c,w,a:a*.6,k});pl(circ(x,y,R*1.26),{c,w:w*.6,a:a*.4,k})}
// ---------- scene plumbing
function cue(s,ph){const n=x=>x.replace(/[“”"]/g,'');for(const u of s.subs){const e=n(u.en),i=e.indexOf(ph);if(i>=0)return u.s+(u.e-u.s)*.93*i/e.length}throw Error(`P${P.n}: no phrase "${ph}"`)}
// runs only the scenes visible at t, with a soft cross-fade and a slight push of the camera
function scenes(t,S,fns,X=.9){S.forEach((s,i)=>{if(!fns[i])return;const a=i?ramp(t,s.start-X*.5,X):1,b=i<S.length-1?1-ramp(t,s.end-X*.5,X):1,k=Math.min(a,b);if(k<=.003)return;g.save();GA=k;const z=1+.035*(1-a)-.0*(1-b)+.025*(1-b);g.translate(W/2,H/2);g.scale(z,z);g.translate(-W/2,-H/2);blurDone=false;fns[i](t,s,p=>cue(s,p),t-s.start);g.restore();GA=1})}
// the verse alone, whole, in one or two lines; returns when it leaves
function verse(t,s,ref,ur,endPhrase){const v=P.verses[s.verse],a0=s.start+.5,end=endPhrase?cue(s,endPhrase)-.5:s.end+9,a=Math.min(ramp(t,a0,1.4),1-ramp(t,end,.9));if(a<=0)return end;
  const cut=s.verse==='17:1'?v.indexOf('ٱلَّذِى بَـٰرَكْنَا'):-1,L=cut>0?[v.slice(0,cut).trim(),v.slice(cut)]:[v],two=L.length>1,x=150,w=W-300,y=two?250:285,h=two?480:400;
  g.save();const keep=GA;GA*=a;al(.5);g.fillStyle='#040818';g.fillRect(x,y,w,h);glow(W/2,y+h/2,760,GOLD,.12);for(const sx of[x,x+w])for(const sy of[y,y+h]){g.save();g.beginPath();g.rect(x,y,w,h);g.clip();rosette(sx,sy,120,{n:12,a:.55,w:1.3});g.restore()}
  pl([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],{close:true,c:GOLD,w:1.6,a:.8});pl([[x+12,y+12],[x+w-12,y+12],[x+w-12,y+h-12],[x+12,y+h-12]],{close:true,c:GOLD,w:.8,a:.45});
  L.forEach((l,i)=>T(l,W/2,two?y+185+i*165:y+225,{size:two?74:s.verse==='51:56'?98:s.verse==='33:46'?92:112,font:'AmiriQuran',w:400,rtl:true,grad:1,max:w-330}));
  T(ref,W/2-24,y+h+72,{size:32,align:'right',color:DIM});T(ur,W/2+24,y+h+72,{size:34,font:'Nastaliq',rtl:true,align:'left',color:'#9fe6de'});g.restore();GA=keep;return end}
function chrome(t){const e=P.frames/P.fps;const s=P.scenes.find(s=>t<s.end)||P.scenes.at(-1);T(String(P.n).padStart(2,'0'),70,84,{size:26,w:700,color:GOLD,align:'left',a:.95*ramp(t,.6)});T(P.title,122,84,{size:26,w:500,color:DIM,align:'left',a:.95*ramp(t,.6)});
  const r=s.src.split(';').map(x=>x.trim()).filter(x=>!/^(Ch\.|Cover|Sources)/.test(x)).join('   ·   ');if(r)T(r,W-70,84,{size:26,w:500,color:'#9fe6de',align:'right',a:.95*show(t,s.start+.5,s.end-.5,.6)})}
function subtitles(t){const q=g.createLinearGradient(0,860,0,H);q.addColorStop(0,'rgba(3,6,20,0)');q.addColorStop(.55,'rgba(3,6,20,.72)');q.addColorStop(1,'rgba(3,6,20,.92)');g.globalAlpha=1;g.fillStyle=q;g.fillRect(0,860,W,H-860);
  for(const s of P.scenes)for(const u of s.subs)if(t>=u.s-.05&&t<u.e){const a=Math.min(clamp((t-u.s+.05)/.2),clamp((u.e-t)/.2));T(u.en,W/2,968,{size:42,a,sh:10});T(u.bn,W/2,1034,{size:40,font:'Bengali',color:'#9fe6de',a,sh:10})}}
async function boot(d){const s=document.createElement('script');s.src=`parts/p${String(d.n).padStart(2,'0')}.js`;await new Promise((r,j)=>{s.onload=r;s.onerror=j;document.body.append(s)});await Promise.all([...document.fonts].map(f=>f.load()));init(d)}
function frame(i){const t=i/P.fps,e=P.frames/P.fps;GA=1;blurDone=false;g.setTransform(1,0,0,1,0,0);PARTS[P.n](t,P.scenes);GA=1;finish();chrome(t);subtitles(t);g.globalAlpha=1;g.drawImage(GRAIN,0,0);const k=Math.min(ramp(t,0,P.n===1?1.2:.7),1-ramp(t,e-(P.n===13?2.5:.7),P.n===13?2.3:.65));if(k<1){g.fillStyle=`rgba(3,6,20,${1-k})`;g.fillRect(0,0,W,H)}}
async function shot(i,q=.95){frame(i);const b=await new Promise(r=>cv.toBlob(r,'image/jpeg',q));return await new Promise(r=>{const f=new FileReader;f.onload=()=>r(f.result.split(',')[1]);f.readAsDataURL(b)})}
