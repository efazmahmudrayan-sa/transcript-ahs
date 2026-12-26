"""Sound for the upright reels, laid under the silent picture. Usage: reel_sound.py BUILD HUM48.wav OUTDIR [numbers]"""
import sys,json,subprocess,pathlib,numpy as np,soundfile as sf
B,H,O=pathlib.Path(sys.argv[1]),sys.argv[2],pathlib.Path(sys.argv[3]);D=json.load(open(pathlib.Path(__file__).parent/'../data/reels.json'));R=48000;END=2.4
hum=sf.read(H,dtype='f4')[0];lv=10**(-25/20)/np.sqrt(np.mean(hum**2))
for n in map(int,sys.argv[4:] or range(1,11)):
    r=D[n-1];v=[]
    for p,i in r['seg']:
        s=json.load(open(B/f'p{p:02}.json'))['scenes'][i-1];w=sf.read(B/f'p{p:02}.wav',dtype='f4')[0];x=w[round(s['start']*R):round(s['end']*R)].copy();k=480;x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k);v.append(x)
    v=np.concatenate(v+[np.zeros(round(END*R),'f4')]);N=len(v);o=(n*41*R)%(len(hum)-N-R);m=hum[o:o+N]
    k=N//480+1;e=np.array([np.sqrt(np.mean(v[min(i*480,N-480):][:480]**2)+1e-12) for i in range(k)]);talk=np.convolve(np.convolve((e>.012).astype(float),np.ones(60),'same')>0,np.ones(50)/50,'same');q=np.arange(k)/100
    g=(1-.45*talk)*np.clip(q/.6,0,1)*np.clip((N/R-q)/1.8,0,1);G=np.interp(np.arange(N)/R,q,g).astype('f4')
    a=O/f"{r['id']}.wav";sf.write(a,v[:,None]*.708+m*(G*lv)[:,None],R,subtype='FLOAT')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(O/f"{r['id']}.video.mp4"),'-i',str(a),'-af','alimiter=limit=0.84:level=false','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',str(O/f"{r['id']}.mp4")],check=True);print(r['id'],round(N/R,1))
