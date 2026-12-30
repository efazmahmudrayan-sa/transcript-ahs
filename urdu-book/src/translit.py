"""রোমান সংকেত -> বাংলা উচ্চারণ, এবং উর্দু বানানের সঙ্গে ব্যঞ্জন-কাঠামো মিলিয়ে দেখা।"""
import re, unicodedata
ZW = '\u200c'
H = '\u09cd'
N = '\u09bc'
CONS = {'chh':'ছ','kh':'খ','gh':'ঘ','ch':'চ','jh':'ঝ','Th':'ঠ','Dh':'ঢ','Rh':'\u09dd','th':'থ','dh':'ধ',
 'ph':'ফ','bh':'ভ','sh':'শ','k':'ক','g':'গ','j':'জ','T':'ট','D':'ড','R':'\u09dc','t':'ত','d':'দ','n':'ন',
 'p':'প','b':'ব','m':'ম','r':'র','l':'ল','s':'স','h':'হ','x':'খ'+N,'G':'গ'+N,'q':'ক'+N,'z':'জ'+N,
 'Z':'ঝ'+N,'f':'ফ'+N}
IND = {'aa':'আ','ii':'ঈ','uu':'ঊ','ai':'অ্যা','au':'অও','a':'অ','i':'ই','u':'উ','e':'এ','o':'ও'}
DEP = {'aa':'া','ii':'ী','uu':'ূ','ai':'্যা','au':'ও','a':'','i':'ি','u':'ু','e':'ে','o':'ো'}
OVR = {'kyaa':'কেয়া','kyuuN':'কিউঁ'}
TOK = re.compile(r"chh|[kgcjTDRtdpbs]h|aa|ii|uu|ai|au|[aiueokgjTDRtdnpbmrlshxGqzZfvwyN']")
OKJ = {'n':'t d T D th dh Th Dh n m','m':'m b p bh','s':'t k p T th s','l':'l','k':'k','t':'t','d':'d dh','b':'b',
 'p':'p','j':'j','ch':'ch chh','T':'T Th','g':'g','sh':'k t','D':'D'}
RPHALA = set('k g t d p b m s sh T D bh dh'.split())

def word(w):
    if w in OVR: return OVR[w]
    t = []; i = 0
    while i < len(w):
        m = TOK.match(w, i)
        if not m: raise ValueError('bad roman: ' + w)
        t.append(m.group()); i = m.end()
    out = ''; prev = None      # prev: 'C' (vowel pending) | 'V' | None
    for i, x in enumerate(t):
        nx = t[i+1] if i+1 < len(t) else None
        pv = t[i-1] if i else None
        if x == "'":
            if prev == 'C' and nx and nx not in IND: out += H + ZW
            prev = 'V' if prev else None
            continue
        if x == 'N':
            if out.endswith('য়') and pv == 'ai': out = out[:-2] + 'ঁ' + 'য়'
            else: out += 'ঁ'
            continue
        if x in IND:
            last = nx is None or (nx == 'N' and i+2 == len(t))
            out += DEP[x] if prev == 'C' else IND[x]
            if x == 'ai' and last: out += 'য়'
            prev = 'V'; continue
        if x in 'vw':
            if nx in ('v', 'w'): continue
            if prev == 'C' : out += H + ZW
            if nx in IND: out += 'ওয়'; prev = 'C'
            else: out += 'ও'; prev = 'V'
            continue
        if x == 'y':
            if nx == 'y': continue
            if prev == 'C': out += 'িয়'
            elif prev is None: out += 'ইয়'
            else: out += 'য়'
            prev = 'C'; continue
        c = CONS[x]
        if x == 'n' and nx in ('ch', 'chh', 'j', 'jh'): c = 'ঞ'
        if x == 'n' and nx in ('k', 'g', 'kh', 'gh'): c = 'ঙ'
        if prev == 'C':
            join = (pv == 'r' and x not in ('r','R','Rh')) or x in OKJ.get(pv, '').split() or (x == 'r' and pv in RPHALA) \
              or (pv == 'n' and x in ('ch','chh','j','jh','k','g','kh','gh'))
            out += H if join else H + ZW
        out += c; prev = 'C'
    return out

def bn(s):
    s = re.sub(r"[A-Za-z']+", lambda m: word(m.group()), s)
    s = re.sub(r'(?<!\.)\.(?!\.)', '।', s)
    return s.replace('ড়', '\u09dc').replace('ঢ়', '\u09dd').replace('য়', '\u09df')

# ---- যাচাই ----
UM = {'ب':'b','پ':'p','ت':'t','ط':'t','ٹ':'T','ث':'s','س':'s','ص':'s','ج':'j','چ':'c','ح':'h','خ':'x','د':'d','ڈ':'D',
 'ذ':'z','ز':'z','ض':'z','ظ':'z','ژ':'Z','ر':'r','ڑ':'R','ش':'S','غ':'G','ف':'f','ق':'q','ک':'k','گ':'g','ل':'l','م':'m',
 'ن':'n','ں':'n'}
BAD = set('يكهىة')
def skel_u(u):
    if BAD & set(u): return 'BADCHAR'
    return re.sub(r'(.)\1+', r'\1', ''.join(UM.get(c, '') for c in u if c not in 'ح'))
def skel_r(r):
    r = r.replace('chh','c').replace('ch','c').replace('sh','S')
    r = re.sub(r"[aiueovwyh'\s.,?!;:()/\-–…A-MO-QU-WYHX]", lambda m: m.group() if m.group() in 'GDR' else '', r)
    return re.sub(r'(.)\1+', r'\1', r.replace('N','n'))
def check(u, r):
    a, b = skel_u(u), skel_r(r)
    return None if a == b else f'{u} | {r}   [{a} / {b}]'
