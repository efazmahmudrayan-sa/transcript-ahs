"""Joins the 13 parts, lays the hum under the voice (silent while a verse is shown) and shifts the subtitles. Usage: join.py BUILDDIR OUTDIR"""
import numpy as np,soundfile as sf,sys,json,re,subprocess,pathlib
B,O=map(pathlib.Path,sys.argv[1:3]); O.mkdir(exist_ok=True,parents=True); ps=[json.load(open(B/f'p{n:02}.json')) for n in range(1,14)]
(B/'join.txt').write_text(''.join(f"file '{B}/p{p['n']:02}.mp4'\n" for p in ps))
# video is copied; sound is made again from the wav files so no gap appears between parts
R=48000; v=np.concatenate([sf.read(B/f"p{p['n']:02}.wav",dtype='f4')[0] for p in ps]); n=len(v)
subprocess.run([sys.executable,str(pathlib.Path(__file__).parent/'music.py'),str(n/R),str(B/'hum.wav')],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(B/'hum.wav'),'-ar',str(R),'-c:a','pcm_f32le',str(B/'hum48.wav')],check=True); m=sf.read(B/'hum48.wav',dtype='f4')[0]; m=np.pad(m,((0,max(0,n-len(m))),(0,0)))[:n]
F=100; k=n//(R//F)+1; g=np.ones(k); q=np.arange(k)/F; o=0          # g: level of the hum, 100 values a second
e=np.array([np.sqrt(np.mean(v[min(i*480,n-480):][:480]**2)+1e-12) for i in range(k)]); talk=np.convolve(np.convolve((e>.012).astype(float),np.ones(60),'same')>0,np.ones(50)/50,'same'); g=1-.45*talk
for p in ps:
    for s in p['scenes']:
        if s['verse']: a,b=o+s['start'],o+s['voice']; g*=np.clip(np.maximum((a+.1-q)/1.2,(q-b)/2.5),0,1)
    o+=p['frames']/p['fps']
g*=np.clip(q/2,0,1)*np.clip((q[-1]-q)/3,0,1); G=np.interp(np.arange(n)/R,q,g).astype('f4'); lv=10**(-25/20)/np.sqrt(np.mean(m**2))
sf.write(B/'mix.wav',v[:,None]*.708+m*(G*lv)[:,None],R,subtype='FLOAT'); sf.write(B/'hum_only.wav',m*(G*lv)[:,None],R,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(B/'join.txt'),'-i',str(B/'mix.wav'),'-af','alimiter=limit=0.84:level=false','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',str(O/'miraj.mp4')],check=True)
def sh(s,o):
    h,m,x=s.replace(',','.').split(':'); v=round((int(h)*3600+int(m)*60+float(x)+o)*1000); return f"{v//3600000:02}:{v//60000%60:02}:{v//1000%60:02},{v%1000:03}"
for l in('en','bn'):
    o=0;n=0;out=[]
    for p in ps:
        for b in re.split(r'\n\s*\n',(B/f"p{p['n']:02}.{l}.srt").read_text().strip()):
            r=b.split('\n'); a,z=r[1].split(' --> '); n+=1; out.append(f"{n}\n{sh(a,o)} --> {sh(z,o)}\n"+'\n'.join(r[2:]))
        o+=p['frames']/p['fps']
    (O/f'miraj.{l}.srt').write_text('\n\n'.join(out)+'\n'); print(l,n)
