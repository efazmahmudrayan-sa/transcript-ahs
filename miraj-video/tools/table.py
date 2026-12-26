"""Scene table (HTML) from data/video.yaml and the measured audio. Usage: table.py AUDIODIR FONTDIR OUT.html"""
import sys,yaml,json,pathlib,base64,html,re,glob
D=yaml.safe_load(open(pathlib.Path(__file__).parent.parent/'data/video.yaml')); A,F,O=map(pathlib.Path,sys.argv[1:4])
LEAD,TAIL=D['settings']['lead'],D['settings']['tail']
mm=lambda s:f"{int(s)//60}:{int(s)%60:02}"
def font(n,pat):
    b=base64.b64encode(open(glob.glob(f'{F}/{pat}')[0],'rb').read()).decode(); return f"@font-face{{font-family:'{n}';src:url(data:font/woff2;base64,{b}) format('woff2')}}"
css=''.join([font('Hon','*scheherazade*/package/files/*arabic-400-normal.woff2'),font('Nas','*nastaliq*/package/files/*arabic-400-normal.woff2'),font('Qur','*amiri-quran*/package/files/*arabic-400-normal.woff2')])
def txt(t):
    t=html.escape(t.strip(),quote=False)
    t=re.sub('([\ufd40-\ufdff])',r'<b class=h>\1</b>',t)
    def a(m): return m[0] if 'class=h' in m[0] else f'<span class="{"ur" if re.search("[ہےیکگںپچڑٹھ]",m[0]) else "ar"}" dir=rtl>{m[0]}</span>'
    return re.sub('[\u0600-\u06ff][\u0600-\u06ff ،۔≠←:·]*[\u0600-\u06ff]',a,t)
t=0;body=[];wc=0;rows=[]
for p in D['parts']:
    st=t;c=[]
    for i,s in enumerate(p['scenes'],1):
        sec=json.load(open(A/f"p{p['n']:02}_s{i}.json"))['sec']; d=LEAD+s.get('silent',0)+(1 if s.get('silent') else 0)+sec+s.get('tail',TAIL); wc+=len(s['say'].split())
        v=''
        if 'verse' in s: v=f"<p class=q dir=rtl>{D['verses'][s['verse']]}</p><p class=n>{s['silent']} সেকেন্ড নীরব, তারপর অর্থ</p>"
        scr='<br>'.join(txt(x) for x in re.split(r'\||\s{4,}',s['screen']))
        c.append(f"<article><h3>{p['n']}.{i}<time>{mm(t)} – {mm(t+d)}</time></h3>{v}<p class=say>{txt(s['say'])}</p><dl><dt>পর্দায় লেখা</dt><dd>{scr}</dd><dt>নড়াচড়া</dt><dd>{txt(s['move'])}</dd><dt>উৎস</dt><dd>{txt(s['src'])}</dd></dl></article>"); t+=d
    body.append(f"<section id=p{p['n']}><h2><span>{p['n']}</span>{txt(p['title'])}<time>{mm(st)} – {mm(t)}</time></h2>{''.join(c)}</section>"); rows.append((p['n'],mm(st),mm(t),round(t-st)))
print('total',mm(t),round(t,1),'words',wc);[print(*r) for r in rows]
O.write_text(f"""<!DOCTYPE html><html lang=bn><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>মিরাজ ভিডিও: দৃশ্য তালিকা</title><style>{css}
*{{box-sizing:border-box}}body{{margin:0;background:#0b1433;color:#f4efe2;font:17px/1.6 system-ui,'Noto Sans Bengali',sans-serif}}main{{max-width:760px;margin:auto;padding:28px 18px 60px}}
h1{{font-size:27px;line-height:1.3;margin:0 0 6px}}.lead{{color:#c3c9dd;margin:0 0 26px}}
h2{{display:flex;align-items:baseline;gap:12px;font-size:21px;line-height:1.3;margin:44px 0 6px;padding-top:16px;border-top:1px solid #d9b25f}}h2 span{{color:#d9b25f}}time{{margin-left:auto;font-size:15px;font-weight:400;color:#7fd3cc;white-space:nowrap;font-variant-numeric:tabular-nums}}
article{{padding:16px 0 18px;border-bottom:1px solid #26356b}}h3{{display:flex;margin:0 0 6px;font-size:15px;color:#d9b25f}}.say{{margin:0 0 12px}}
dl{{display:grid;grid-template-columns:auto 1fr;gap:5px 14px;margin:0;font-size:15px;color:#c3c9dd}}dt{{color:#7fd3cc;white-space:nowrap}}dd{{margin:0;overflow-wrap:anywhere}}
.h{{font:400 1.25em Hon,serif}}.ar{{font-family:Hon,serif;font-size:1.25em}}.ur{{font-family:Nas,serif;line-height:2.1}}.q{{font:26px/2.1 Qur,Hon,serif;text-align:center;color:#f0d58f;margin:8px 0 0}}.n{{text-align:center;margin:0 0 12px;font-size:14px;color:#c3c9dd}}</style>
<main><h1>মিরাজ ভিডিও: দৃশ্য তালিকা</h1><p class=lead>মোট {mm(t)} মিনিট · {wc} শব্দ · সময়গুলো আসল কণ্ঠ মেপে বসানো</p>{''.join(body)}</main></html>""")
