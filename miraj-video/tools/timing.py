"""Measure when each subtitle line is spoken. Usage: timing.py AUDIODIR BUILDDIR part ...  Writes BUILD/pNN.json, pNN.wav, pNN.en.srt, pNN.bn.srt"""
import sys,yaml,json,pathlib,re,difflib,subprocess
import numpy as np
from faster_whisper import WhisperModel
root=pathlib.Path(__file__).parent.parent; D=__import__('common').load(); S=D['settings']
A,B=map(pathlib.Path,sys.argv[1:3]); B.mkdir(parents=True,exist_ok=True); m=WhisperModel('small.en',compute_type='int8',cpu_threads=4)
SR=48000
def load(f,sr,af='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ar',str(sr),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout,'f4')
def lufs(f):
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1])
al=lambda s:re.sub('[^a-z0-9]','',s.lower())
def stamp(x): x=round(x*1000); return f"{x//3600000:02}:{x//60000%60:02}:{x//1000%60:02},{x%1000:03}"
for n in map(int,sys.argv[3:]):
    p=D['parts'][n-1]; t=0; out=[]; pcm=[]
    for i,s in enumerate(p['scenes'],1):
        f=str(A/f'p{n:02}_s{i}.wav'); assert al(''.join(x[0] for x in s['subs']))==al(s['say']),(n,i,'subtitles differ from narration')
        g=S['lufs']-lufs(f); a=load(f,SR,f'volume={g}dB,alimiter=limit=0.84:level=false'); sec=len(a)/SR
        hy='';ti=[]
        for sg in m.transcribe(load(f,16000),language='en',word_timestamps=True,beam_size=1)[0]:
            for w in sg.words:
                c=al(w.word); hy+=c; ti+=[(w.start+(w.end-w.start)*k/len(c)) for k in range(len(c))]
        ref=al(s['say']); mp={}
        for x in difflib.SequenceMatcher(None,ref,hy,autojunk=False).get_matching_blocks():
            for k in range(x.size): mp[x.a+k]=ti[x.b+k]
        ks=sorted(mp); at=lambda q:float(np.interp(q,ks,[mp[k] for k in ks]))
        sil=s.get('silent',0); rec=None
        # a recording in data/recitation (17-1.mp3 …) takes the place of the silence; it is only levelled, never altered
        if s.get('verse') and (r:=sorted((root/'data/recitation').glob(s['verse'].replace(':','-')+'.*'))): rec=load(str(r[0]),SR,f"volume={S['lufs']-lufs(str(r[0]))}dB,alimiter=limit=0.84:level=false"); sil=len(rec)/SR+.6
        v0=S['lead']+sil+(1 if sil else 0); tail=s.get('tail',S['tail']); q=0; st=[]
        for en,bn in s['subs']: st.append(at(q) if q else 0.0); q+=len(al(en))
        subs=[dict(s=round(t+v0+st[k],3),e=round(t+v0+(st[k+1] if k+1<len(st) else sec+1.2),3),en=e,bn=b) for k,(e,b) in enumerate(s['subs'])]
        d=v0+sec+tail; out.append(dict(start=t,end=t+d,voice=t+v0,voice_end=t+v0+sec,verse=s.get('verse'),silent=sil,src=s['src'],subs=subs))
        gap=np.zeros(round(v0*SR),'f4')
        if rec is not None: k0=round((S['lead']+.9)*SR); gap[k0:k0+len(rec)]=rec[:len(gap)-k0]
        pcm+= [gap,a,np.zeros(round(d*SR)-round(v0*SR)-len(a),'f4')]; t+=d
    fr=round(t*S['fps']); a=np.concatenate(pcm); a=np.pad(a,(0,max(0,fr*SR//S['fps']-len(a))))[:fr*SR//S['fps']]
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-',str(B/f'p{n:02}.wav')],input=a.astype('f4').tobytes(),check=True)
    json.dump(dict(n=n,title=p['title'],verses=D['verses'],frames=fr,fps=S['fps'],colors=D['colors'],scenes=out),open(B/f'p{n:02}.json','w'),ensure_ascii=False,indent=1)
    al_=[x for o in out for x in o['subs']]
    for L in ('en','bn'): (B/f'p{n:02}.{L}.srt').write_text(''.join(f"{k}\n{stamp(x['s'])} --> {stamp(x['e'])}\n{x[L]}\n\n" for k,x in enumerate(al_,1)))
    print(n,fr,round(t,2)); [print(x['s'],x['e'],x['en']) for x in al_]
