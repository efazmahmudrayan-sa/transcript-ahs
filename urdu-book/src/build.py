import re, os, uuid, zipfile, subprocess, json, shutil, copy, tempfile
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement as OE
from translit import bn
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.dirname(HERE)
BNF,URF='Noto Serif Bengali','Noto Nastaliq Urdu'
GREEN,GOLD,INK='14532D','A16207','1F2937'
NAME='Urdu-Master-Book'
SP={'الف':'ক','ب':'খ','گاہک':'ক্রেতা','دکاندار':'দোকানদার','بیرا':'ওয়েটার','مسافر':'যাত্রী','راہگیر':'পথচারী','ڈاکٹر':'ডাক্তার','مریض':'রোগী'}
A='[\u0600-\u06FF]'
TOK=re.compile(r'(\{[^}]*\}|\*\*|'+A+r'(?:[ .+/()]*'+A+r')*(?:\.\.\.)?)')
D=str.maketrans('0123456789','০১২৩৪৫৬৭৮৯')

def el(tag,**k):
    e=OE(tag)
    for a,v in k.items(): e.set(qn('w:'+a),str(v))
    return e
def setfont(rPr,font,size=None,bold=None,color=None,rtl=False):
    for t in ('w:rFonts','w:b','w:bCs','w:color','w:sz','w:szCs','w:rtl','w:lang'):
        for x in rPr.findall(qn(t)): rPr.remove(x)
    rPr.append(el('w:rFonts',ascii=font,hAnsi=font,eastAsia=font,cs=font))
    if bold: rPr.append(el('w:b')); rPr.append(el('w:bCs'))
    if color: rPr.append(el('w:color',val=color))
    if size:
        rPr.append(el('w:sz',val=int(size*2))); rPr.append(el('w:szCs',val=int(size*2)))
    if rtl: rPr.append(el('w:rtl'))
    rPr.append(el('w:lang',val='bn-BD',bidi='ur-PK' if rtl else 'bn-BD'))
def run(p,t,font=BNF,**k):
    r=p.add_run(t); setfont(r._r.get_or_add_rPr(),font,**k); return r
def urdu(p,t,size,color=INK):
    if ' ' in t and all(len(x)==1 for x in t.split(' ')) and not re.search('[+/،]',t): t=t.replace(' ','\u00a0\u00a0')
    run(p,t,URF,size=size,color=color,rtl=True)
def rich(p,t,size=11,color=INK,bold=False,pc=GREEN):
    b=bold
    for x in TOK.split(t):
        if not x: continue
        if x=='**': b=not b
        elif x[0]=='{': run(p,bn(x[1:-1]),size=size,color=pc,bold=b)
        elif re.match(A,x):
            if re.fullmatch(r'[۰-۹ ]+',x): run(p,x,URF,size=size,color=color)
            elif x in '؟۔،' : run(p,x,URF,size=size,color=color,rtl=True)
            else: urdu(p,x,size+.5,color)
        else: run(p,x,size=size,color=color,bold=b)
def shade(pr,fill): pr.append(el('w:shd',val='clear',color='auto',fill=fill))
def bidi(p):
    pPr=p._p.get_or_add_pPr(); pPr.insert_element_before(el('w:bidi'),'w:spacing','w:ind','w:jc','w:rPr')
def tight(p,a=1,b=1): p.paragraph_format.space_before=Pt(a); p.paragraph_format.space_after=Pt(b)

class Book:
    def __init__(s,pages):
        s.pages=pages; s.toc=[]; s.bm=0; s.fresh=True; s.part=0
        d=s.d=Document(); sec=d.sections[0]
        sec.page_width,sec.page_height=Cm(21),Cm(29.7)
        sec.left_margin=sec.right_margin=Cm(2); sec.top_margin=Cm(1.9); sec.bottom_margin=Cm(1.9)
        sec.different_first_page_header_footer=True
        st=d.styles
        for n,sz,c,b4,af in [('Normal',11,INK,0,5),('Heading 1',30,GREEN,220,12),('Heading 2',20,GREEN,0,10),('Heading 3',13.5,GOLD,12,5),('Title',34,GREEN,0,8),('List Bullet',11,INK,0,3)]:
            x=st[n]; setfont(x.element.get_or_add_rPr(),BNF,sz,n not in('Normal','List Bullet'),c)
            x.paragraph_format.space_before=Pt(b4); x.paragraph_format.space_after=Pt(af)
            if n[0]=='H': x.paragraph_format.keep_with_next=True
        for x in st['Title'].element.pPr.findall(qn('w:pBdr')): st['Title'].element.pPr.remove(x)
        st['Normal'].paragraph_format.line_spacing=1.0
        d.core_properties.title='উর্দু শেখার মাস্টার বই'; d.core_properties.author=''; d.core_properties.comments=''
        d.core_properties.language='bn-BD'
        f=sec.footer.paragraphs[0]; f.alignment=AL.CENTER
        run(f,'উর্দু শেখার মাস্টার বই  •  ',size=9,color='6B7280')
        for kind,txt in (('begin',0),(0,'PAGE'),('separate',0),('t','1'),('end',0)):
            r=run(f,'',size=9,color='6B7280')._r
            if kind=='t': t=OE('w:t'); t.text='1'; r.append(t)
            elif kind: r.append(el('w:fldChar',fldCharType=kind))
            else: t=OE('w:instrText'); t.text=' PAGE '; r.append(t)
    def head(s,t,lvl):
        p=s.d.add_heading('',lvl); sz={1:30,2:20,3:13.5}[lvl]; c={1:GREEN,2:GREEN,3:GOLD}[lvl]
        rich(p,t,sz,c,True,pc=c)
        if lvl<3:
            s.bm+=1; n=f'_ch{s.bm}'
            p._p.insert(1,el('w:bookmarkStart',id=s.bm,name=n)); p._p.append(el('w:bookmarkEnd',id=s.bm))
            s.toc.append((lvl,t,n)); br=lvl==1 or s.fresh or (s.part==3 and not t.startswith('সংখ্যা'))
            p.paragraph_format.page_break_before=br
            if not br: p.paragraph_format.space_before=Pt(26)
            s.fresh=lvl==1; s.part+=lvl==1
        return p
    def cover(s):
        d=s.d
        p=d.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.space_before=Pt(110); urdu(p,'اردو سیکھیں',44,GOLD)
        p=d.add_paragraph(style='Title'); p.alignment=AL.CENTER; run(p,'উর্দু শেখার মাস্টার বই',size=36,bold=True,color=GREEN)
        p=d.add_paragraph(); p.alignment=AL.CENTER; run(p,'বাংলা উচ্চারণ ও অর্থসহ, শূন্য থেকে সাবলীল',size=15,color=INK)
        p=d.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.space_before=Pt(60)
        run(p,'বর্ণমালা  •  উচ্চারণ  •  ব্যাকরণ  •  শব্দভাণ্ডার  •  কথোপকথন',size=12,color=GOLD,bold=True)
        p=d.add_paragraph(); p.alignment=AL.CENTER; run(p,'অনুশীলনী ও উত্তর  •  ৬০ দিনের পরিকল্পনা',size=12,color=GOLD,bold=True)
    def contents(s,items):
        p=s.d.add_paragraph(); p.paragraph_format.page_break_before=True; p.paragraph_format.space_after=Pt(8)
        run(p,'সূচিপত্র',size=22,bold=True,color=GREEN)
        for lvl,t,n in items:
            p=s.d.add_paragraph(); tight(p,7 if lvl==1 else 0,1); p.paragraph_format.keep_with_next=lvl==1
            if lvl==2: p.paragraph_format.left_indent=Cm(.6)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(17),alignment=2,leader=1)
            h=el('w:hyperlink',anchor=n,history=1); k=len(p._p)
            rich(p,t.replace('|',': '),11.5 if lvl==1 else 10.5,GREEN if lvl==1 else INK,lvl==1,pc=GREEN if lvl==1 else INK)
            run(p,'\t'+str(s.pages.get(n,'')).translate(D),size=10.5,color=INK)
            for r in list(p._p)[k:]: h.append(r)
            p._p.append(h)
    def table(s,hdr,rows,w,kinds,zebra=True,sz=10.5):
        """kinds: u=উর্দু, p=উচ্চারণ, m=অর্থ/মিশ্র, n=সংখ্যা"""
        tot=sum(w); w=[int(x/tot*9638) for x in w]
        t=s.d.add_table(0,len(w)); t.autofit=False; pr=t._tbl.tblPr
        for x in pr.findall(qn('w:tblW')): pr.remove(x)
        pr.append(el('w:tblW',w=sum(w),type='dxa'))
        b=el('w:tblBorders')
        for e in ('top','bottom','insideH'): b.append(el('w:'+e,val='single',sz=4,space=0,color='D1D5DB'))
        pr.append(b); m=el('w:tblCellMar')
        for e in('left','right'): m.append(el('w:'+e,w=90,type='dxa'))
        lay=pr.find(qn('w:tblLayout'))
        if lay is not None: pr.remove(lay); pr.append(lay)
        pr.append(m)
        lk=pr.find(qn('w:tblLook'))
        if lk is not None: pr.remove(lk); pr.append(lk)
        for g,x in zip(t._tbl.tblGrid.findall(qn('w:gridCol')),w): g.set(qn('w:w'),str(x))
        for i,row in enumerate([hdr]+rows):
            r=t.add_row(); tp=r._tr.get_or_add_trPr(); tp.append(el('w:cantSplit'))
            if i==0: tp.append(el('w:tblHeader'))
            for c,x,k,cw in zip(r.cells,row,kinds,w):
                tc=c._tc.get_or_add_tcPr()
                for y in tc.findall(qn('w:tcW')): tc.remove(y)
                tc.insert(0,el('w:tcW',w=cw,type='dxa'))
                if i==0: shade(tc,GREEN)
                elif zebra and i%2==0: shade(tc,'F3F7F4')
                tc.append(el('w:vAlign',val='center'))
                p=c.paragraphs[0]; tight(p,1.5,1.5)
                if i==0 or (i==1 and len(rows)>1) : p.paragraph_format.keep_with_next=True
                if i==0:
                    if k=='u': p.alignment=AL.RIGHT
                    rich(p,x,sz-.5,'FFFFFF',True,pc='FFFFFF')
                elif not x: pass
                elif k=='u': bidi(p); urdu(p,x,13)
                elif k=='p': run(p,x[1:] if x[0]=='=' else bn(x),size=sz,color=GREEN)
                elif k=='n': run(p,x,size=sz,bold=True,color=GOLD)
                else: rich(p,x,sz)
        p=s.d.add_paragraph(); tight(p,0,0); p.paragraph_format.line_spacing=Pt(8)
    def block(s,m,L):
        R=[l.split('|') for l in L]
        if m=='v':
            two=[a+(R[i+1] if i+1<len(R) else ['','','']) for i,a in enumerate(R) if i%2==0]
            s.table(['উর্দু','উচ্চারণ','অর্থ']*2,two,[1.05,1.1,1.35]*2,'upm'*2,sz=10)
        elif m=='s': s.table(['উর্দু','উচ্চারণ','অর্থ'],R,[1.25,1.2,1.15],'upm')
        elif m=='d': s.table(['কে','উর্দু','উচ্চারণ','অর্থ'],[[SP[a]]+b for a,*b in R],[.55,1.25,1.2,1.15],'nupm')
        elif m=='o': s.table(['শব্দ','উচ্চারণ','অর্থ','বিপরীত','উচ্চারণ','অর্থ'],R,[.9,1.1,1.3,.9,1.1,1.3],'upmupm',sz=10)
        elif m=='n':
            c=[[str(i+1).translate(D),*r] for i,r in enumerate(R)]+[['','','']]*2
            s.table(['নং','উর্দু','উচ্চারণ']*3,[c[i]+c[i+34]+c[i+68] for i in range(34)],[.6,1.1,1.25]*3,'nup'*3,sz=10)
        elif m=='t':
            h,rows=R[0],R[1:]
            assert all(len(r)==len(h) for r in rows),(h,[r for r in rows if len(r)!=len(h)])
            w=[]
            for i in range(len(h)):
                ln=[len(re.sub(r'[{}*\u0981-\u0983\u09bc-\u09cd\u200c\u064b-\u0652]','',re.sub(r'\{([^}]*)\}',lambda q:bn(q[1]),r[i]))) for r in rows+[h]]
                w.append(min(30,max(max(ln[:-1]),ln[-1]*1.15,4.5))+3)
            ks=''.join('u' if all(re.match(A,r[i]) and TOK.fullmatch(r[i]) for r in rows) else 'm' for i in range(len(h)))
            s.table(h,rows,w,ks)
        elif m=='c':
            u,r,b=R[0]
            p=s.d.add_paragraph(); p.alignment=AL.CENTER; tight(p,24,0); p.paragraph_format.keep_with_next=True; urdu(p,u,18,GOLD)
            for t,c in((bn(r),GREEN),(b,INK)):
                p=s.d.add_paragraph(); p.alignment=AL.CENTER; run(p,t,size=12,color=c)
    def box(s,t):
        p=s.d.add_paragraph(); pPr=p._p.get_or_add_pPr(); tight(p,5,7)
        p.paragraph_format.left_indent=p.paragraph_format.right_indent=Cm(.3)
        b=el('w:pBdr')
        for e,z,c in(('top',2,'FEF6E0'),('left',24,GOLD),('bottom',2,'FEF6E0'),('right',2,'FEF6E0')): b.append(el('w:'+e,val='single',sz=z,space=5,color=c))
        sh=el('w:shd',val='clear',color='auto',fill='FEF6E0')
        pPr.insert_element_before(b,'w:shd','w:tabs','w:spacing','w:ind','w:jc'); pPr.insert_element_before(sh,'w:tabs','w:spacing','w:ind','w:jc')
        a,c,r=t.partition(':')
        if c and len(a)<32 and '{' not in a: rich(p,a+':',11,GOLD,True); t=r
        rich(p,t,11)
    def body(s,text):
        L=text.split('\n'); i=0
        while i<len(L):
            l=L[i]; i+=1
            if not l.strip(): continue
            if l[0]=='@':
                m=l[1]; B=[l[3:]] if m=='t' else []
                while i<len(L) and L[i].strip() and not re.match(r'[#@]|! ',L[i]): B.append(L[i]); i+=1
                q=s.d.paragraphs[-1]._p; body=s.d.element.body
                if body.index(q)==len(body)-2 and q.xpath('./w:r'): s.d.paragraphs[-1].paragraph_format.keep_with_next=True
                s.block(m,B)
            elif l.startswith('### '): s.head(l[4:],3)
            elif l.startswith('## '): s.head(l[3:],2)
            elif l.startswith('# '):
                a,b=l[2:].split('|'); p=s.head(a,1); p.alignment=AL.CENTER; s.toc[-1]=(1,l[2:],s.toc[-1][2])
                p=s.d.add_paragraph(); p.alignment=AL.CENTER; run(p,b,size=18,color=GOLD,bold=True)
            elif l.startswith('! '): s.box(l[2:])
            elif l.startswith('- '): rich(s.d.add_paragraph(style='List Bullet'),l[2:])
            elif re.match(r'\d+\. ',l):
                p=s.d.add_paragraph(); p.paragraph_format.left_indent=Cm(.9); p.paragraph_format.first_line_indent=Cm(-.7); tight(p,0,3)
                p.paragraph_format.tab_stops.add_tab_stop(Cm(.9))
                n,t=l.split('. ',1); run(p,n.translate(D)+'.\t',size=11,bold=True,color=GOLD); rich(p,t)
            else: rich(s.d.add_paragraph(),l)

def embed(path):
    tmp=path+'.t'; F=[(BNF,'embedRegular','NotoSerifBengali-Regular'),(BNF,'embedBold','NotoSerifBengali-Bold'),(URF,'embedRegular','NotoNastaliqUrdu-Regular')]
    zi=zipfile.ZipFile(path); zo=zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED)
    fx={BNF:'',URF:''}; rel=''
    for i,(fam,tag,fn) in enumerate(F,1):
        g=str(uuid.uuid5(uuid.NAMESPACE_DNS,fn)).upper(); key=bytes.fromhex(g.replace('-',''))[::-1]
        b=bytearray(open(f'{HERE}/fonts/{fn}.ttf','rb').read())
        for j in range(32): b[j]^=key[j%16]
        zo.writestr(f'word/fonts/font{i}.odttf',bytes(b))
        fx[fam]+=f'<w:{tag} r:id="rId{i}" w:fontKey="{{{g}}}"/>'
        rel+=f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/font" Target="fonts/font{i}.odttf"/>'
    zo.writestr('word/_rels/fontTable.xml.rels','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+rel+'</Relationships>')
    for n in zi.namelist():
        x=zi.read(n)
        if n=='word/fontTable.xml':
            x=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:fonts xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'+''.join(f'<w:font w:name="{k}"><w:charset w:val="00"/><w:family w:val="auto"/><w:pitch w:val="variable"/>{v}</w:font>' for k,v in fx.items())+'</w:fonts>').encode()
        if n=='[Content_Types].xml': x=x.replace(b'<Default ',b'<Default Extension="odttf" ContentType="application/vnd.openxmlformats-officedocument.obfuscatedFont"/><Default ',1)
        if n=='word/settings.xml':
            x=re.sub(rb'<w:zoom[^>]*/>',b'<w:zoom w:percent="100"/>',x)
            x=re.sub(rb'(<w:zoom[^>]*/>)',rb'\1<w:embedTrueTypeFonts/>',x,count=1)
        zo.writestr(n,x)
    zo.close(); shutil.move(tmp,path)
def pdf(path):
    subprocess.run(['soffice','--headless','--convert-to','pdf:writer_pdf_Export:{"ExportBookmarks":{"type":"boolean","value":"true"}}','--outdir',OUT,path],check=True,capture_output=True)
text='\n'.join(open(f'{HERE}/book{i}.txt').read() for i in range(1,5))
pages={}; items=[]
for k in range(3):
    b=Book(pages); b.cover()
    if not items: x=Book({}); x.body(text); items=x.toc
    b.contents(items); b.body(text); path=f'{OUT}/{NAME}.docx'; b.d.save(path); embed(path); pdf(path)
    from pypdf import PdfReader
    r=PdfReader(f'{OUT}/{NAME}.pdf'); flat=[]
    def walk(o,d=1):
        for q in o:
            if isinstance(q,list): walk(q,d+1)
            else: flat.append((d,r.get_destination_page_number(q)+1))
    walk(r.outline)
    # level-3 বাদ: outline গভীরতা নয়, ক্রম ধরে মেলানো
    seq=[(l) for l in re.findall(r'^(#{1,3}) ',text,re.M)]; assert len(seq)==len(flat),(len(seq),len(flat))
    pg=[f[1] for q,f in zip(seq,flat) if len(q)<3]; new={n:p for (_,_,n),p in zip(items,pg)}
    if new==pages: break
    pages=new
print('pages',len(r.pages),'passes',k+1)
