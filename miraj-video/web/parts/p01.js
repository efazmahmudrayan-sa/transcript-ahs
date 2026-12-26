PARTS[1]=(t,S)=>{
  const [a,b]=S,cue=(s,i)=>s.subs[i].s,G=C.gold,TL=C.teal,BASE=880;
  const names=cue(b,0)-.6,legend=cue(b,2)-.2,quest=cue(b,4)-.5,line=cue(b,5)-2.6;
  backdrop(t,1,[W/2,BASE,560,430]);
  // seven arcs, first to seventh
  const first=1.4,soft=1-.62*ramp(t,names,1.6)+.25*ramp(t,quest,1.6),breathe=1+.004*Math.sin(t*.5);
  for(let i=0;i<7;i++){const k=ramp(t,first+i*.95,1.9),c=i%2?TL:G;trace(oval(W/2,BASE,(560+i*66)*breathe,(430+i*58)*breathe),k,c,i===6?4:3,.85*soft,10);
    const h=t-(first+i*.95+1.1);if(h>0&&h<2)trace(oval(W/2,BASE,560+i*66,430+i*58),1,c,9,.16*Math.sin(h/2*Math.PI),18)}
  // horizon
  const hz=ramp(t,.6,2);g.fillStyle=hex('#070c20',.85*hz);g.fillRect(0,BASE,W,H-BASE);trace([[W/2,BASE],[W/2-W*.5*hz,BASE]],1,G,2,.5*hz);trace([[W/2,BASE],[W/2+W*.5*hz,BASE]],1,G,2,.5*hz);
  // title, then it rises to make room for the speaker
  const up=ramp(t,names,1.6),out=ramp(t,legend-.9,1);
  const ta=ramp(t,1.0,1.8)*(1-out);
  glow(W/2,mix(650,560,up),420,G,.10*ta);
  text('Al-Isra wal-Miraj',W/2,mix(645,575,up),{size:mix(100,84,up),font:'Amiri',color:'#f2d58e',a:ta,glow:18});
  text('اسراء و معراج',W/2,790,{size:76,font:'Nastaliq',rtl:true,a:ramp(t,2.6,1.6)*(1-ramp(t,names,.9))});
  const sp=ramp(t,names+.7,1.3)*(1-out);
  text('Shaykh Muhammad Saqib Iqbal',W/2,695,{size:52,w:600,a:sp});
  text('شیخ محمد ثاقب اقبال',W/2+190,800,{size:42,font:'Nastaliq',rtl:true,color:'#a9e2dc',a:sp});
  text('Bolton Conference',W/2-190,800,{size:38,color:'#a9e2dc',a:sp});
  // the labels used throughout the video
  const L=t=>1-ramp(t,quest-.5,.9);
  text('Labels you will see',W/2,560,{size:52,w:600,a:ramp(t,legend+.2,.9)*L(t)});
  [['Corrected',G,-220,660],['Weak report','#e39a72',220,660],['Not verified','#b7c0dc',-220,762],["The Shaykh’s view",TL,220,762]].forEach(([s,c,x,y],i)=>chip(s,W/2+x,y+16*(1-ramp(t,cue(b,3)-.3+i*.75,.9)),c,ramp(t,cue(b,3)-.3+i*.75,.9)*L(t)));
  // one line: Makkah, Jerusalem, then up to the question
  const q=ramp(t,quest,1.4);kaaba(300,BASE,.95,q);aqsa(1610,BASE,1.0,ramp(t,quest+.5,1.4));
  text('Makkah',300,BASE-185,{size:36,w:600,a:q,halo:14});text('Jerusalem',1610,BASE-200,{size:36,w:600,a:ramp(t,quest+.5,1.4),halo:14});
  const Q=[W/2,560],k=clamp((t-line)/4.6),kk=k*k*(3-2*k);
  const path=[...bez([362,860],[640,812],[1240,812],[1486,860]),...bez([1486,860],[1400,640],[1180,600],[1010,560]).slice(1)];
  const head=trace(path,kk,G,4,.95,14);if(head&&kk<1){glow(...head,70,'#ffe9bd',.8);g.fillStyle='#fff6df';g.beginPath();g.arc(...head,6,0,7);g.fill()}
  const qa=ramp(t,line+4.1,1.3);glow(Q[0],Q[1]-30,260,G,.30*qa*(.85+.15*Math.sin(t*1.4)));text('?',Q[0],Q[1]+40,{size:190,font:'Amiri',color:'#f2d58e',a:qa,glow:24});
  text('One night?',W/2,690,{size:64,font:'Amiri',a:ramp(t,line+4.9,1.2)});
  text('ایک رات؟',W/2,768,{size:46,font:'Nastaliq',rtl:true,color:'#a9e2dc',a:ramp(t,line+5.5,1.2)});
};
