"""Speak every scene of data/video.yaml. Usage: tts.py OUTDIR [part ...]. Finished scenes are skipped."""
import sys,re,yaml,pathlib,hashlib,json,os
import soundfile as sf
from misaki import en,espeak
from kokoro_onnx import Kokoro
root=pathlib.Path(__file__).parent.parent
D=__import__('common').load(); S=D['settings']
LEX=yaml.safe_load(open(root/'data/pronounce.yaml'))
out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True); want={int(x) for x in sys.argv[2:]}
M=os.environ.get('TTS_MODELS','.')
k=Kokoro(M+'/kokoro-v1.0.onnx',M+'/voices-v1.0.bin')
g=en.G2P(trf=False,british=True,fallback=espeak.EspeakFallback(british=True))
rx=re.compile('('+'|'.join(sorted(map(re.escape,LEX['words']),key=len,reverse=True))+r')(?![A-Za-z])')
def mark(t):
    t=re.sub(r'\s*ﷺ(?=(.?))',lambda m:', '+LEX['honorifics']['ﷺ']+('' if m[1] in '.,:;?!' else ','),t)       # set off by commas, as it is spoken
    for c,s in LEX['honorifics'].items(): t=t.replace(c,s)
    return rx.sub(lambda m:f"[{m[1]}](/{LEX['words'][m[1]]}/)",re.sub('["“”]','',t))
for p in D['parts']:
    if want and p['n'] not in want: continue
    for i,s in enumerate(p['scenes'],1):
        ps=g(mark(s['say']))[0]; f=out/f"p{p['n']:02}_s{i}"
        key=hashlib.sha1(f"{ps}{S['voice']}{S['speed']}".encode()).hexdigest()
        if f.with_suffix('.json').exists() and json.load(open(f.with_suffix('.json')))['key']==key: continue
        a,sr=k.create(ps,voice=S['voice'],speed=S['speed'],is_phonemes=True,lang='en-gb')
        sf.write(f.with_suffix('.wav'),a,sr); json.dump(dict(key=key,sec=len(a)/sr,ps=ps),open(f.with_suffix('.json'),'w'),ensure_ascii=False)
