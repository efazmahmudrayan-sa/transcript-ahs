"""উর্দু বানান আর উচ্চারণের ব্যঞ্জন-কাঠামো মেলে কি না দেখে।"""
import re
from translit import *
n=0;bad=[]
AR=r'[\u0600-\u06FF][\u0600-\u06FF ]*'
nums=[]
for f in range(1,5):
    mode=None
    for ln,l in enumerate(open(f'book{f}.txt'),1):
        l=l.rstrip('\n')
        if set('يكهىة')&set(l): bad.append((f,ln,'ARABIC LETTER',l))
        if not l.strip(): mode=None;continue
        if l[0]=='@': mode=l[1]; head=True; continue
        if mode and re.match(r'#|! ',l): mode=None
        c=l.split('|'); P=[]
        if mode in('v','s','n','c'):P=[(c[0],c[1])]; need={'n':2}.get(mode,3)
        elif mode=='o':P=[(c[0],c[1]),(c[3],c[4])];need=6
        elif mode=='d':P=[(c[1],c[2])];need=4
        if mode in tuple('vsncod') and len(c)!=need: bad.append((f,ln,'COLS',l))
        if mode=='n': nums.append(c[0])
        if mode not in tuple('vsncod'):
            P=[(m[1],m[2]) for m in re.finditer('('+AR+r')\s*\|?\s*\{([^}]*)\}',l)]
            for m in re.finditer(r'\{([^}]*)\}',l):
                try: bn(m[1])
                except Exception as e: bad.append((f,ln,str(e),l))
        for u,r in P:
            n+=1
            if r.startswith('='): continue
            try:
                bn(r); e=check(re.sub('[()]','',u),r)
                if e: bad.append((f,ln,'',e))
            except Exception as e: bad.append((f,ln,str(e),l))
print(n,'pairs;',len(nums),'numbers;',len(bad),'issues')
for b in bad: print(*b)
