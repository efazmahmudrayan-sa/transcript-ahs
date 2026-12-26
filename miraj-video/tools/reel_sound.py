"""Sound for the upright reels, laid under the silent picture. Usage: reel_sound.py BUILD OUTDIR [numbers]
Music comes from data/music (named in data/reels.json): -26 LUFS in the gaps, half as strong while the narrator speaks."""
import sys,re,json,subprocess,pathlib,numpy as np,soundfile as sf
B,O=map(pathlib.Path,sys.argv[1:3]);root=pathlib.Path(__file__).parent.parent;D=json.load(open(root/'data/reels.json'));R=48000;END=2.4
for n in map(int,sys.argv[3:] or range(1,11)):
    r=D[n-1];v=[]
    for p,i in r['seg']:
        s=json.load(open(B/f'p{p:02}.json'))['scenes'][i-1];w=sf.read(B/f'p{p:02}.wav',dtype='f4')[0];x=w[round(s['start']*R):round(s['end']*R)].copy();k=480;x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k);v.append(x)
    v=np.concatenate(v+[np.zeros(round(END*R),'f4')]);N=len(v);f,at=r['music'];src=['-ss',str(at),'-t',str(N/R),'-i',str(root/'data/music'/f)]
    # a gentle dip where consonants live keeps the words clear
    eq='highpass=f=45,equalizer=f=2200:t=q:w=0.8:g=-4';L=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-nostats',*src,'-af',eq+',ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr)[-1])
    m=np.frombuffer(subprocess.run(['ffmpeg','-v','error',*src,'-af',eq,'-ar',str(R),'-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2)
    if len(m)<N-R//5: raise SystemExit(f'{f} is too short for {r["id"]}')
    m=np.pad(m,((0,max(0,N-len(m))),(0,0)))[:N]*10**((-26-L)/20)
    k=N//480+1;e=np.array([np.sqrt(np.mean(v[min(i*480,N-480):][:480]**2)+1e-12) for i in range(k)]);talk=np.convolve(np.convolve((e>.012).astype(float),np.ones(60),'same')>0,np.ones(50)/50,'same');q=np.arange(k)/100
    last=np.flatnonzero(e>.012)[-1]/100;g=(1-.5*talk)*(1+.5*np.clip((q-last-.4)/.8,0,1))*np.clip(q/.3,0,1)*np.clip((N/R-q)/1.6,0,1);G=np.interp(np.arange(N)/R,q,g).astype('f4');bed=m*G[:,None]
    sf.write(O/f"{r['id']}.bed.wav",bed,R,subtype='FLOAT');a=O/f"{r['id']}.wav";sf.write(a,v[:,None]*.708+bed,R,subtype='FLOAT')
    t=np.interp(np.arange(N)/R,q,talk)>.99;db=lambda x:20*np.log10(np.sqrt(np.mean(x**2)))
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(O/f"{r['id']}.video.mp4"),'-i',str(a),'-af','alimiter=limit=0.84:level=false','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',str(O/f"{r['id']}.mp4")],check=True)
    print(r['id'],f,round(N/R,1),'voice over music while talking: %.1f dB'%(db(v[t]*.708)-db(bed[t])))
