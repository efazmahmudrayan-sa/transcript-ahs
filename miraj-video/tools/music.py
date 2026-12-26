"""Background sound without instruments: a computed choir-like hum, soft air and long echo. Usage: music.py SECONDS OUT.wav"""
import sys,numpy as np,soundfile as sf
from scipy.signal import fftconvolve,butter,sosfilt
sec=float(sys.argv[1]);R=24000;N=int((sec+4)*R);rng=np.random.default_rng(17);M=2048
hz=lambda n:440*2**((n-69)/12)
def table(f,F):                                   # one period of a sung vowel; F = (centre, width, gain)
    k=np.arange(1,int(9000/f)+1);h=k*f;a=k**-1.15*sum(g*np.exp(-((h-c)/w)**2) for c,w,g in F)+.012*k**-1.6
    x=np.arange(M+1)/M*2*np.pi;p=rng.uniform(0,6.28,len(k));w=sum(A*np.sin(q*x+z) for A,q,z in zip(a,k,p));return w/np.abs(w).max()
OO=[(330,150,1),(800,190,.35),(2400,350,.05)];AH=[(620,190,1),(1080,220,.55),(2600,400,.09)];MM=[(260,150,1),(1000,250,.08)]
L=np.zeros(N,'f4');Rr=np.zeros(N,'f4')
def sing(m,t0,d,g,F,pan,att=2.5,rel=3.5,det=0,glide=None):
    i=int(t0*R);n=min(int((d+rel)*R),N-i)
    if n<R:return
    t=np.arange(n)/R;dr=np.interp(t,np.linspace(0,n/R,max(3,int(n/R*2))),rng.normal(0,2.2,max(3,int(n/R*2))))
    v=5.0+rng.uniform(-.4,.4);c=det+dr+7*np.clip((t-.8)/1.5,0,1)*np.sin(2*np.pi*v*t+rng.uniform(0,6))
    if glide is not None:c=c+(glide-m)*100*np.exp(-t/.09)
    f=hz(m)*2**(c/1200);ph=np.cumsum(f)/R%1;e=np.clip(t/att,0,1);e=e*e*(3-2*e);q=np.clip((d+rel-t)/rel,0,1);e*=q*q*(3-2*q)
    y=(np.interp(ph*M,np.arange(M+1),table(hz(m),F))*e*g).astype('f4');L[i:i+n]+=y*np.cos(pan*np.pi/2);Rr[i:i+n]+=y*np.sin(pan*np.pi/2)
# slow voices around D: every group holds one chord of the calm natural-minor scale
CH=[(38,50,57,62,65),(38,50,55,62,67),(36,48,55,60,64),(38,50,57,62,69),(34,46,53,58,65),(36,48,55,60,67),(38,50,57,60,65),(38,45,50,57,62)];t=0;i=0;D=11
while t<sec:
    for j,m in enumerate(CH[i%8]):
        for s in range(3 if j>1 else 2): sing(m,t+rng.uniform(0,.5),D,[.20,.22,.15,.11,.075][j],AH if j>1 and i%4==3 else OO,rng.uniform(.15,.85),3.2,4.2,rng.normal(0,6))
    t+=D;i+=1
# one hummed line, step by step, with rests
SC=[62,64,65,67,69,70,72,74];p=4;t=8.;last=None
while t<sec-14:
    for _ in range(rng.integers(4,7)):
        p=int(np.clip(p+rng.choice([-2,-1,-1,1,1,2]),0,7));d=rng.choice([1.6,2.2,3.2]);sing(SC[p],t,d,.085,MM if rng.random()<.5 else OO,.5,.35,1.1,0,last);last=SC[p];t+=d
    sing(SC[0 if p<4 else 4],t,4.5,.085,OO,.5,.5,2.5,0,last);last=None;t+=4.5+rng.uniform(5,9)
# air
a=sosfilt(butter(2,[180,900],'band',fs=R,output='sos'),rng.normal(0,1,N));a*=.012*(1+.6*np.sin(2*np.pi*np.arange(N)/R/17));L+=a;Rr+=np.roll(a,R//40)
n=int(5.5*R);tt=np.arange(n)/R;out=[]
for x in(L,Rr):
    h=rng.normal(0,1,n)*np.exp(-tt*1.35)*np.clip(tt/.03,0,1);h=sosfilt(butter(2,3600,fs=R,output='sos'),h);h/=np.sqrt((h*h).sum());out.append(.62*x+.62*fftconvolve(x,h)[:N])
o=np.stack(out,1)[:int(sec*R)];o=sosfilt(butter(2,70,'high',fs=R,output='sos'),o,axis=0);o/=np.abs(o).max()/.5;sf.write(sys.argv[2],o.astype('f4'),R)
