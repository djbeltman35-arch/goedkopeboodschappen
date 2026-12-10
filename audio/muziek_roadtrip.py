# Eigen, rechtenvrij deuntje uit de EuroRoadRules-video-tools (108 bpm, akkoorden am/c/d). Gebruik: python3 muziek_roadtrip.py <duur> uit.wav [seed] [prog]
# Erik koos dit deuntje op 10 dec 2026 voor alle reels (seed 11, prog am = de EuroRoadRules-intro).
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
import sys
SR=44100; BPM=108; beat=60/BPM; DUR=float(sys.argv[1])
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
def env(n,a=0.005,d=0.3,s=0.6,r=0.2,hold=None):
    t=np.arange(n)/SR; e=np.ones(n)
    ai=int(a*SR); e[:ai]=np.linspace(0,1,ai) if ai>0 else 1
    e*=np.exp(-np.maximum(t-a,0)/d)*(1-s)+s
    ri=int(r*SR); 
    if ri<n: e[-ri:]*=np.linspace(1,0,ri)
    return e
def add(buf,start,sig,g=1.0):
    i=int(start*SR); j=min(N,i+len(sig))
    if i<N: buf[i:j]+=sig[:j-i]*g
def note(f,length,wave='saw',a=0.01,d=0.4,s=0.5,r=0.15,det=0.0):
    n=int(length*SR); t=np.arange(n)/SR
    if wave=='saw':
        x=sum(np.sin(2*np.pi*f*k*t*(1+det))/k for k in range(1,12))*0.5
    elif wave=='sq':
        x=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,12,2))*0.6
    else: x=np.sin(2*np.pi*f*t)
    return x*env(n,a,d,s,r)
def lp(x,fc):
    b,a=butter(2,fc/(SR/2)); return lfilter(b,a,x)
def kick():
    n=int(0.35*SR); t=np.arange(n)/SR; f=50+90*np.exp(-t*25)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*8)
def snare():
    n=int(0.2*SR); t=np.arange(n)/SR
    return (np.random.randn(n)*0.6*np.exp(-t*18)+np.sin(2*np.pi*190*t)*np.exp(-t*25)*0.5)
def hat(o=False):
    n=int((0.18 if o else 0.05)*SR); t=np.arange(n)/SR
    x=np.random.randn(n); b,a=butter(2,7000/(SR/2),'high'); return lfilter(b,a,x)*np.exp(-t*(12 if o else 60))
np.random.seed(int(sys.argv[3]) if len(sys.argv)>3 else 11)
mid=lambda m:440*2**((m-69)/12)
# chord progression (C - G - Am - F) bright road-trip feel, 1 bar each (4 beats)
PROGS={'am':([[57,60,64],[53,57,60,65],[60,64,67],[55,59,62,67]],[45,41,36,43]),
       'c':([[60,64,67],[55,59,62,67],[57,60,64],[53,57,60,65]],[36,43,45,41]),
       'd':([[62,66,69],[59,62,66],[55,59,62],[57,61,64]],[38,35,43,45])}
prog,bassn=PROGS[sys.argv[4] if len(sys.argv)>4 else 'am']
bar=4*beat; nbars=int(np.ceil(DUR/bar))
for b in range(nbars):
    t0=b*bar; ch=prog[b%4]
    intro = b<1; outro = t0>DUR-bar*1.2
    # pads
    for m in ch:
        sig=lp(note(mid(m),bar,'saw',a=0.25,d=1.5,s=0.7,r=0.4,det=0.002),2200)
        add(L,t0,sig,0.05); add(R,t0,lp(note(mid(m),bar,'saw',a=0.25,d=1.5,s=0.7,r=0.4,det=-0.003),2200),0.05)
    if intro: continue
    # bass: eighth notes
    for k in range(8):
        sig=lp(note(mid(bassn[b%4]),beat/2*0.95,'sq',a=0.005,d=0.15,s=0.3,r=0.05),900)
        add(L,t0+k*beat/2,sig,0.16); add(R,t0+k*beat/2,sig,0.16)
    if outro: continue
    # drums
    for k in range(4):
        add(L,t0+k*beat,kick(),0.45); add(R,t0+k*beat,kick(),0.45)
        if k in (1,3): add(L,t0+k*beat,snare(),0.22); add(R,t0+k*beat,snare(),0.25)
        for h in range(2):
            hh=hat(o=(h==1 and k==3)); add(L,t0+k*beat+h*beat/2,hh,0.07); add(R,t0+k*beat+h*beat/2,hh,0.09)
    # arpeggio pluck from bar 2
    if b>=2:
        arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12]
        for k in range(8):
            m=arp[k%4]; sig=lp(note(mid(m),beat/2,'sq',a=0.002,d=0.12,s=0.0,r=0.05),3500)
            pan=0.3 if k%2 else 0.7
            add(L,t0+k*beat/2,sig,0.07*(1-pan)*2); add(R,t0+k*beat/2,sig,0.07*pan*2)
# final hit
fin=DUR-bar*1.2
for m in [48,60,64,67,72]:
    s=lp(note(mid(m),3.0,'saw',a=0.01,d=1.2,s=0.2,r=1.0),3000); add(L,fin,s,0.06); add(R,fin,s,0.06)
add(L,fin,kick(),0.6); add(R,fin,kick(),0.6)
st=np.stack([L,R],1)
# fades
f=int(0.6*SR); st[:f]*=np.linspace(0,1,f)[:,None]; st[-int(1.5*SR):]*=np.linspace(1,0,int(1.5*SR))[:,None]
st/=np.max(np.abs(st))*1.12
wavfile.write(sys.argv[2],SR,(st*32767).astype(np.int16)); print('ok')
