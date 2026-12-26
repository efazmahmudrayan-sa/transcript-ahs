"""Script with times, English and Bengali, from the timing files. Usage: script.py BUILDDIR OUT.md"""
import sys,json,pathlib
B,O=map(pathlib.Path,sys.argv[1:3]); mm=lambda s:f"{int(s)//60}:{int(s)%60:02}"; t=0; out=[]; wc=0
for n in range(1,14):
    P=json.load(open(B/f'p{n:02}.json')); out.append(f"\n## {n}. {P['title']} ({mm(t)})\n")
    for i,s in enumerate(P['scenes'],1):
        out.append(f"\n### {n}.{i} · {mm(t+s['start'])}\n\nSource: {s['src']}\n")
        if s.get('verse'): out.append(f"\n> {P['verses'][s['verse']]}\n>\n> Quran {s['verse']}, shown in silence for {s['silent']} seconds\n")
        for u in s['subs']: out.append(f"\n{u['en']}  \n{u['bn']}\n"); wc+=len(u['en'].split())
    t+=P['frames']/P['fps']
O.write_text(f"# al-Isra wal-Miraj: script\n\nLength {mm(t)} · {wc} words\n"+''.join(out)); print(mm(t),wc)
