// Upright 1080x1920 version. The scenes of the film are drawn on a clear sheet and their pieces are set out again for a phone.
const RW=1080,RH=1920,Z=1.25,END=2.4,out=document.createElement('canvas'),og=(out.width=RW,out.height=RH,out.getContext('2d')),sg=g,[TMP,tx]=mk(1400,1400);
cv.width=W*Z;cv.height=H*Z;let R,cur=0,curA=1,sky='blue',skipT=null,FP={},seg=[];
shade=()=>{};const bg0=bg;bg=(t,o={})=>{sky=o.v||'blue';g.clearRect(0,0,W,H)};
pr=(f=>(...a)=>{const q=f(...a);if(q&&P.n===4)q[0]-=95;return q})(pr);cue=(f=>(s,p)=>f(s,p==='twenty-eight'?'a new prayer':p))(cue);
const T0=T,K0_=K,UR0=UR,glow0=glow,pl0=pl;
T=(s,x,y,o={})=>(o.size===300&&o.a<=.161)||(skipT&&g===sg&&skipT(x,y,s))?0:T0(s,x,y,o);
K=(s,x,y,t,t0,o={})=>skipT&&g===sg&&skipT(x,y,s)?undefined:K0_(s,x,y,t,t0,o);
AR=(f=>(s,x,y,t,t0,o={})=>skipT&&g===sg&&skipT(x,y,s)?undefined:f(s,x,y,t,t0,o))(AR);
pill=(f=>(s,x,y,a,o)=>skipT&&g===sg&&skipT(x,y,s)?0:f(s,x,y,a,o))(pill);
glow=(x,y,r,c,a)=>r>=850?0:glow0(x,y,r,c,a);pl=(p,o={})=>o.w===26?p[0]:pl0(p,o);
blurred=()=>{if(!blurDone){b2.clearRect(0,0,480,270);b2.filter='blur(9px)';b2.drawImage(g===sg?cv:out,-8,-8,496,286);b2.filter='none';blurDone=true}return B2};
scenes=(t,S,fns)=>{g.save();GA=1;blurDone=false;fns[cur](t,S[cur],p=>cue(S[cur],p),t-S[cur].start);g.restore();GA=1};
// one piece: source x,y,w,h → centre x, top y, scale; a = strength; f = soft edge
function win([x,y,w,h],cx,ty,k,a=1,f=46){if(a<=.003)return;const m=Math.min(1,1300/w,1300/h)*1,q=Math.min(k,m*1),pw=Math.ceil(w*k),ph=Math.ceil(h*k),dw=Math.min(1400,pw),dh=Math.min(1400,ph);tx.globalCompositeOperation='source-over';tx.clearRect(0,0,1400,1400);tx.drawImage(cv,x*Z,y*Z,w*Z,h*Z,0,0,dw,dh);
  if(f){tx.globalCompositeOperation='destination-in';for(const [x1,y1] of[[dw,0],[0,dh]]){const q=tx.createLinearGradient(0,0,x1,y1),e=Math.min(.49,f/(x1||y1));q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(e,'#000');q.addColorStop(1-e,'#000');q.addColorStop(1,'rgba(0,0,0,0)');tx.fillStyle=q;tx.fillRect(0,0,dw,dh)}}
  og.globalAlpha=clamp(a);og.drawImage(TMP,0,0,dw,dh,cx-pw/2,ty,pw,ph);og.globalAlpha=1}
const M=RW/2,two=(L,kl,RR,kr,y=350,gap=8)=>{win(L,M,y,kl);win(RR,M,y+L[3]*kl+gap,kr,1,8)};
const tiles=(b,k,y=360,n=3,a=1,f=4)=>b.forEach((r,i)=>{const w=r[2]*k,row=i/2|0,last=n===3&&i===2;win(r,last?M:M+(i%2?1:-1)*(w/2+7),y+row*(r[3]*k+12),k,a,f)});
const cards3=(y,h)=>[165,710,1255].map(x=>[x-6,y,512,h]);
// how each scene is laid out; text that would be too small is written again at full size
const LAY={
 '2.2':(t,c)=>{const q=c('Who causes it?')-.35;if(t<q)win([480,280,960,430],M,560,1.08);else tiles(G6,.93,350,6)},
 '2.3':()=>tiles(G6,.93,350,6),
 '3.1':(t,c)=>{const k=ramp(t,c('Sayr is')-.5,.7);win([110,110,840,720],M,410,1.14,1-k,4);win([970,110,840,720],M,410,1.14,k,4)},
 '3.2':(t,c)=>{const k=ramp(t,c('And the Miraj')-.5,.8);win([110,130,840,740],M,345,.64,1-k);win([950,180,840,610],M,800,.82,1-k,4);win([130,60,980,810],M,340,.75,k);win([1090,290,800,400],M+20,955,.82,k,8)},
 '4.3':(t,c)=>{win([0,60,1172,810],M,350,.88);const q=['From Makkah','From al-Aqsa','From the first','From there','And beyond'].map(c);q.forEach((z,i)=>win([1172,122+i*150,636,146],M,1110,1.4,i<4?show(t,z-.2,q[i+1]-.4,.4):ramp(t,z-.2,.4),4))},
 '5.1':()=>two([130,60,980,810],.6,[1080,210,760,550],.84),
 '5.2':(t,c)=>{const x=c('Even so'),k=ramp(t,x,2.2);win([60,110,1560,760],M,380,.69,1-k);win([90,50,1220,850],M,350,.86,k)},
 '5.3':()=>{win([345,110,1290,662],M,440,.83);win([500,774,920,106],M,1090,1.06,1,4)},
 '5.5':(t,c)=>{const a=c('A square'),b=c('Living'),q=c('It\'s impossible');win([140,120,810,712],M,400,1.18,Math.min(ramp(t,a-.5,.6),1-ramp(t,b-.6,.6)),4);win([970,120,810,712],M,400,1.18,Math.min(ramp(t,b-.6,.6),1-ramp(t,q-.7,.6)),4)},
 '6.1':()=>two([90,40,980,830],.66,[1040,230,780,490],.86),
 '7.1':()=>tiles(cards3(284,542),.85,350),'7.2':()=>tiles(cards3(284,542),.85,350),
 '8.1':()=>two([110,130,1010,680],.72,[1170,220,700,580],.84,355),
 '8.2':()=>{win([700,250,520,130],M,345,.95,1,4);win([158,402,934,410],M,475,1.06,1,4);win([1084,402,690,410],M,915,1.02,1,4)},
 '8.3':()=>tiles([430,960,1490].map(x=>[x-262,250,524,570]),.82,350,3,1,60),
 '10.1':()=>tiles(cards3(274,562),.84,350),
 '10.2':()=>two([240,40,800,830],.63,[1100,270,730,560],.84)};
const G6=[0,1,2,3,4,5].map(i=>[164+i%3*540,164+(i/3|0)*345,512,322]);
for(const i of[2,3,4,5,6])LAY['6.'+i]=()=>two([60,40,960,830],.575,[1070,200,760,630],.77,345,0);
const SKIP={'5.2':x=>x>=1150,'5.5':(x,y,s)=>x===W/2};
const OVER={
 '8.2':(t,c)=>{const q=c('Seventeen');GA=1-ramp(t,q-.6,.6);K('Fifty rakahs,',M,730,t,P.scenes[1].start+.3,{size:110,w:300});K('every day',M,860,t,P.scenes[1].start+.8,{size:110,w:700,color:GOLD});GA=1},
 '5.2':(t,c)=>{const v=c('Voyager'),m=c('It moves'),is=c('and it has'),x=c('Even so'),y=c('would take'),e=c('And all');GA=1-ramp(t,x-.7,.6);K('Voyager 1',M,1000,t,v,{size:92,w:700});K('launched 1977',M,1062,t,v+.6,{size:44,w:300,color:PALE});pill('17 km every second',M,1140,ramp(t,m),{size:38,c:GOLD});pill('Interstellar since 2012',M,1230,ramp(t,is),{size:38});
   GA=1-ramp(t,e-.6,.6);if(t>y-.3)T((1.76*out3((t-y)/3)).toFixed(2),M,1130,{size:190,w:300,color:GOLD,a:ramp(t,y-.3,.6),sh:20});K('billion years to cross the galaxy',M,1210,t,y+.4,{size:50,w:600});GA=1;K('All of it beneath',M,1110,t,e,{size:80,w:300});K('the first heaven',M,1205,t,e+.8,{size:80,w:700,color:TEAL})},
 '5.5':(t,c)=>{const a=c('A square'),q=c('It\'s impossible'),s=P.scenes[4];GA=1-ramp(t,a-1,.5);K('Which kind',M,740,t,s.start+.6,{size:120,w:300});K('of impossible?',M,880,t,s.start+1,{size:120,w:700});GA=1;K('“It’s impossible',M,640,t,q,{size:104,w:300});K('for you,',M,760,t,q+.35,{size:104,w:300});K('but it’s not impossible',M,910,t,q+1.3,{size:82,w:700,color:PALE});K('for Allah.”',M,1040,t,q+1.9,{size:120,w:700,color:PALE})}};
function lines(s,size,w,font,max){g.font=`${w} ${size}px ${font}, Honorific, Manrope`;g.letterSpacing='0px';const W0=g.measureText(s).width,ws=s.split(' '),put=lim=>{const L=[''];for(const k of ws){const c=L.at(-1)?L.at(-1)+' '+k:k;if(L.at(-1)&&g.measureText(c).width>lim)L.push(k);else L[L.length-1]=c}return L};for(let n=Math.ceil(W0/max);;n++)for(let l=W0/n;l<=max;l+=8){const L=put(l);if(L.length<=n)return L}}
function vsky(t){const s=1.05+.03*Math.sin(t*.06),h=RH*s,w=h*16/9;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.fillStyle=DEEP;g.fillRect(0,0,RW,RH);g.globalAlpha=1;g.imageSmoothingQuality='high';g.drawImage(nebula(sky),(RW-w)/2+140*Math.sin(t*.05),(RH-h)/2,w,h);
  for(const s of ST){const z=((s[2]-t*.4)%30+30)%30+.6,x=M+s[1]/z*620,y=RH/2+s[0]/z*620;if(x<0||x>RW||y<0||y>RH)continue;g.globalAlpha=clamp((30-z)/6)*clamp((z-.6)/1.5)*(.3+.6*s[3]);g.fillStyle=s[3]>.75?PALE:'#cfe0ff';g.beginPath();g.arc(x,y,(.8+s[3]*1.8)*Math.min(2.4,3/Math.sqrt(z))*.6,0,TAU);g.fill()}
  g.globalAlpha=1;let q=g.createLinearGradient(0,0,0,420);q.addColorStop(0,'rgba(3,6,20,.75)');q.addColorStop(1,'rgba(3,6,20,0)');g.fillStyle=q;g.fillRect(0,0,RW,420);q=g.createLinearGradient(0,1050,0,RH);q.addColorStop(0,'rgba(3,6,20,0)');q.addColorStop(.38,'rgba(3,6,20,.74)');q.addColorStop(1,'rgba(3,6,20,.92)');g.fillStyle=q;g.fillRect(0,1050,RW,RH-1050)}
function hook(a){GA=1;T(R.hook[0],M,205,{size:78,w:700,a,sh:18,max:980});T(R.hook[1],M,298,{size:78,w:700,a,sh:18,max:980,color:GOLD})}
async function reelBoot(r,ds){R=r;await boot(ds[0]);for(const d of ds.slice(1))if(d.n!==ds[0].n)throw Error('one part per reel');let o=0;seg=r.seg.map(([p,i])=>{const s=P.scenes[i-1],x={i:i-1,o,s:s.start,d:s.end-s.start};o+=x.d;return x});R.len=o;return o+END}
function reelFrame(i){const t=i/30,x=seg.find(x=>t<x.o+x.d);if(x){const T1=x.s+t-x.o,key=P.n+'.'+(x.i+1),s=P.scenes[x.i],u=t-x.o,first=x===seg[0],last=x===seg.at(-1);cur=x.i;const fade=Math.min(first?1:ramp(u,0,.4),1-ramp(u,x.d-.32,.42));
    skipT=SKIP[key]||null;g=sg;g.setTransform(Z,0,0,Z,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';GA=1;PARTS[P.n](T1,P.scenes);GA=1;
    // bloom
    bx.clearRect(0,0,480,270);bx.filter='brightness(.92) contrast(1.75) blur(5px)';bx.drawImage(cv,0,0,480,270);bx.filter='none';g.setTransform(Z,0,0,Z,0,0);g.globalAlpha=.5;g.globalCompositeOperation='lighter';g.drawImage(BC,0,0,W,H);g.globalCompositeOperation='source-over';
    g=og;vsky(t);const c=p=>cue(s,p);const keep=og.globalAlpha;if(fade<1){/* fade by drawing over a copy of the sky */}
    LAY[key](T1,c);if(OVER[key]){blurDone=false;OVER[key](T1,c)}GA=1;
    if(fade<1){const f=1-fade;const[c2,x2]=reelFrame.sky??=mk(RW,RH);x2.drawImage(out,0,0);const sv=g;vsky(t);g.globalAlpha=fade;g.drawImage(c2,0,0);g.globalAlpha=1}
    hook(1-ramp(t,R.len-.3,.4));if(R.tag)T(R.tag,M,118,{size:30,w:600,color:'#9fe6de',a:1-ramp(t,R.len-.3,.4)});
    for(const v of s.subs)if(T1>=v.s-.05&&T1<v.e){const a=Math.min(clamp((T1-v.s+.05)/.15),clamp((v.e-T1)/.15)),E=lines(v.en,52,600,'Manrope',950),B=lines(v.bn,45,400,'Bengali',950);let y=1495-(E.length*64+B.length*62)/2+30;for(const l of E){T(l,M,y,{size:52,w:600,a,sh:14,max:980});y+=64}y+=8;for(const l of B){T(l,M,y,{size:45,font:'Bengali',color:'#9fe6de',a,sh:14,max:980});y+=62}}
  }else{const u=t-R.len;g=og;vsky(t);GA=1;const a=ramp(u,0,.5);rosette(M,760,300,{n:12,rot:t*.05,a:.55*a,w:1.8});glow(M,760,420,GOLD,.3*a);T('One Night,',M,745,{size:92,w:700,a,sh:20});T('Seven Heavens',M,845,{size:92,w:300,a,color:PALE,sh:20});T('From the lecture of',M,1230,{size:44,w:300,a});T('Shaykh Muhammad Saqib Iqbal',M,1300,{size:54,w:700,a,color:GOLD,max:960});const k=ramp(u,END-.6,.7);if(k>0){g.globalAlpha=k;g.fillStyle='#030614';g.fillRect(0,0,RW,RH)}}
  g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.drawImage(GRAIN,0,0,RW,H,0,0,RW,H);g.drawImage(GRAIN,0,0,RW,840,0,H,RW,840);g=sg}
async function reelShot(i,q=.94){reelFrame(i);const b=await new Promise(r=>out.toBlob(r,'image/jpeg',q));return await new Promise(r=>{const f=new FileReader;f.onload=()=>r(f.result.split(',')[1]);f.readAsDataURL(b)})}
