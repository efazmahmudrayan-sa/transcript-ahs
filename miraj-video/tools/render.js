// Render one part. node render.js BUILD PART            → BUILD/pNN.mp4 (chunks already finished are kept)
//                  node render.js BUILD PART still 3,9  → stills at those seconds
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs'),path=require('path'),cr=require('crypto');
(async()=>{const [B,n,mode,ts]=process.argv.slice(2),id='p'+String(n).padStart(2,'0'),web=path.join(__dirname,'../web'),D=JSON.parse(fs.readFileSync(`${B}/${id}.json`));
const b=await chromium.launch();const page=async()=>{const p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.goto('file://'+web+'/index.html');await p.evaluate(d=>boot(d),D);return p};
if(mode==='still'){const p=await page();for(const t of ts.split(','))fs.writeFileSync(`${B}/${id}_${t}.jpg`,Buffer.from(await p.evaluate(i=>shot(i),Math.round(t*D.fps)),'base64'));return b.close()}
const key=cr.createHash('sha1').update(JSON.stringify(D)+fs.readFileSync(web+'/engine.js')+fs.readFileSync(web+'/world.js')+fs.readFileSync(`${web}/parts/${id}.js`)).digest('hex').slice(0,10),dir=`${B}/${id}_${key}`;fs.mkdirSync(dir,{recursive:true});
const N=150,jobs=[];for(let a=0;a<D.frames;a+=N)jobs.push([a,Math.min(a+N,D.frames)]);const files=jobs.map(([a])=>`${dir}/${String(a).padStart(6,'0')}.mp4`);let next=0;
await Promise.all([0,1,2,3].map(async()=>{const p=await page();while(next<jobs.length){const j=next++,[a,z]=jobs[j];if(fs.existsSync(files[j]))continue;
 const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',D.fps,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-f','mp4',files[j]+'.tmp'],{stdio:['pipe','inherit','inherit']});
 for(let i=a;i<z;i++)if(!f.stdin.write(Buffer.from(await p.evaluate(i=>shot(i),i),'base64')))await new Promise(r=>f.stdin.once('drain',r));
 f.stdin.end();const c=await new Promise(r=>f.on('close',r));if(c)process.exit(c);fs.renameSync(files[j]+'.tmp',files[j])}}));await b.close();
fs.writeFileSync(dir+'/list.txt',files.map(f=>`file '${path.resolve(f)}'`).join('\n'));
execFileSync('ffmpeg',['-v','error','-y','-f','concat','-safe','0','-i',dir+'/list.txt','-i',`${B}/${id}.wav`,'-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart',`${B}/${id}.mp4`],{stdio:'inherit'});console.log(id,D.frames,'frames')})();
