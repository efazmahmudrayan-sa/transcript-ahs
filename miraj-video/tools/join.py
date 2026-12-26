"""Joins the 13 parts, lays the hum under the voice (silent while a verse is shown) and shifts the subtitles. Usage: join.py BUILDDIR OUTDIR"""
import numpy as np,soundfile as sf,sys,json,re,subprocess,pathlib
B,O=map(pathlib.Path,sys.argv[1:3]); O.mkdir(exist_ok=True,parents=True); ps=[json.load(open(B/f'p{n:02}.json')) for n in range(1,14)]
(B/'join.txt').write_text(''.join(f"file '{B}/p{p['n']:02}.mp4'\n" for p in ps))
# video is copied; sound is made again from the wav files so no gap appears between parts
R=48000; v=np.concatenate([sf.read(B/f"p{p['n']:02}.wav",dtype='f4')[0] for p in ps]); n=len(v)
MU=pathlib.Path(__file__).parent.parent/'data'; PL=json.load(open(MU/'film_music.json'))['pieces']; own=all((MU/'music'/x[2]).exists() for x in PL)
if own:                                                            # supplied music, one piece after another with a soft change
    st=np.cumsum([0]+[p['frames']/p['fps'] for p in ps]); at=[st[p-1]+(ps[p-1]['scenes'][s-1]['start'] if s>1 else 0) for p,s,_,_ in PL]+[n/R]; m=np.zeros((n,2),'f4'); X=.8
    for (p,s,f,o),a,b in zip(PL,at,at[1:]):
        a0,b0=max(0,a-X),min(n/R,b+X); src=['-ss',str(o),'-t',str(b0-a0),'-i',str(MU/'music'/f)]; eq='highpass=f=45,equalizer=f=2200:t=q:w=0.8:g=-4'
        L=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-nostats',*src,'-af',eq+',ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr)[-1])
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error',*src,'-af',eq,'-ar',str(R),'-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2)
        if len(x)<(b0-a0-1)*R: raise SystemExit(f'{f} from {o}s is too short for part {p}: {len(x)/R:.1f} of {b0-a0:.1f}s')
        i=round(a0*R); x=x[:n-i]*10**((-26-L)/20); w=np.minimum(1,np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])/(2*X*R))**.5; m[i:i+len(x)]+=x*w[:,None].astype('f4'); print(p,s,f,round(a,1),round(b-a,1),'s, was',L,'LUFS')
else:
    subprocess.run([sys.executable,str(pathlib.Path(__file__).parent/'music.py'),str(n/R),str(B/'hum.wav')],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(B/'hum.wav'),'-ar',str(R),'-c:a','pcm_f32le',str(B/'hum48.wav')],check=True); m=sf.read(B/'hum48.wav',dtype='f4')[0]; m=np.pad(m,((0,max(0,n-len(m))),(0,0)))[:n]
F=100; k=n//(R//F)+1; g=np.ones(k); q=np.arange(k)/F; o=0          # g: level of the hum, 100 values a second
e=np.array([np.sqrt(np.mean(v[min(i*480,n-480):][:480]**2)+1e-12) for i in range(k)]); talk=np.convolve(np.convolve((e>.012).astype(float),np.ones(60),'same')>0,np.ones(50)/50,'same'); g=1-(.5 if own else .45)*talk
for p in ps:
    for s in p['scenes']:
        if s['verse']: a,b=o+s['start'],o+s['voice']; g*=np.clip(np.maximum((a+.1-q)/1.2,(q-b)/2.5),0,1)
    o+=p['frames']/p['fps']
g*=np.clip(q/2,0,1)*np.clip((q[-1]-q)/3,0,1); G=np.interp(np.arange(n)/R,q,g).astype('f4'); lv=1 if own else 10**(-25/20)/np.sqrt(np.mean(m**2))
sf.write(B/'mix.wav',v[:,None]*.708+m*(G*lv)[:,None],R,subtype='FLOAT'); sf.write(B/'hum_only.wav',m*(G*lv)[:,None],R,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(B/'join.txt'),'-i',str(B/'mix.wav'),'-af','alimiter=limit=0.84:level=false','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',str(O/'miraj.mp4')],check=True)
def sh(s,o):
    h,m,x=s.replace(',','.').split(':'); v=round((int(h)*3600+int(m)*60+float(x)+o)*1000); return f"{v//3600000:02}:{v//60000%60:02}:{v//1000%60:02},{v%1000:03}"
for l in('en','bn'):
    o=0;n=0;out=[]
    for p in ps:
        for b in re.split(r'\n\s*\n',(B/f"p{p['n']:02}.{l}.srt").read_text().strip()):
            r=b.split('\n'); a,z=r[1].split(' --> '); n+=1; out.append(f"{n}\n{sh(a,o)} --> {sh(z,o)}\n"+'\n'.join(r[2:]))
        o+=p['frames']/p['fps']
    (O/f'miraj.{l}.srt').write_text('\n\n'.join(out)+'\n'); print(l,n)
