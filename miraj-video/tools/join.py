"""Joins the 13 parts and shifts their subtitles. Usage: join.py BUILDDIR OUTDIR"""
import sys,json,re,subprocess,pathlib
B,O=map(pathlib.Path,sys.argv[1:3]); O.mkdir(exist_ok=True,parents=True); ps=[json.load(open(B/f'p{n:02}.json')) for n in range(1,14)]
(B/'join.txt').write_text(''.join(f"file '{B}/p{p['n']:02}.mp4'\n" for p in ps))
# video is copied; sound is made again from the wav files so no gap appears between parts
wav=[x for p in ps for x in('-i',str(B/f"p{p['n']:02}.wav"))]
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(B/'join.txt'),*wav,'-filter_complex',''.join(f'[{i}:a]' for i in range(1,14))+'concat=n=13:v=0:a=1[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',str(O/'miraj.mp4')],check=True)
def sh(s,o):
    h,m,x=s.replace(',','.').split(':'); v=round((int(h)*3600+int(m)*60+float(x)+o)*1000); return f"{v//3600000:02}:{v//60000%60:02}:{v//1000%60:02},{v%1000:03}"
for l in('en','bn'):
    o=0;n=0;out=[]
    for p in ps:
        for b in re.split(r'\n\s*\n',(B/f"p{p['n']:02}.{l}.srt").read_text().strip()):
            r=b.split('\n'); a,z=r[1].split(' --> '); n+=1; out.append(f"{n}\n{sh(a,o)} --> {sh(z,o)}\n"+'\n'.join(r[2:]))
        o+=p['frames']/p['fps']
    (O/f'miraj.{l}.srt').write_text('\n\n'.join(out)+'\n'); print(l,n)
