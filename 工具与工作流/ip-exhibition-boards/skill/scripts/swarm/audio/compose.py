"""Design studio. Original 30s instrumental and GUI Foley.
Run python compose.py with NumPy installed. No sample files or network required.
"""
import numpy as np
import wave
from pathlib import Path
rng = np.random.default_rng(19893)
rate = 48000
N = rate * 30
music, foley, send = [np.zeros((N,2)) for _ in range(3)]
out = Path(__file__).resolve().parent
beat = 5 / 12
pi = np.pi

def time(sec):
    return np.arange(round(rate * sec))/rate

def osc(freq, t, phase=0):
    return np.sin(2*pi*freq*t+phase)

def env(t, a, d):
    return (1-np.exp(-t/a))*np.exp(-t/d)

def noise(t, top=8000, bottom=40):
    n=rng.normal(size=len(t))
    freq=np.fft.rfftfreq(len(n),1/rate)
    shape=1/np.sqrt((1+(freq/top)**6)*(1+(bottom/(freq+1e-4))**6))
    n=np.fft.irfft(np.fft.rfft(n)*shape,n=len(t))
    return n/np.std(n)

def put(s,x,vol,pan=0,wet=.0,fx=False):
    j=round(s*rate)
    if j<0 or j>=N: return
    x=x.copy()
    x[-128:]*=np.linspace(1,0,128)
    pos=(np.asarray(pan)+1)*(pi/4)
    pair=np.column_stack((x*np.cos(pos),x*np.sin(pos)))[:N-j]*vol
    target=foley if fx else music
    target[j:j+len(pair)]+=pair
    if wet: send[j:j+len(pair)]+=pair*wet

def f(m):
    return 440 * 2**((m-69)/12)

def mallet(s,n,v=.15,p=0,d=.17):
    t=time(d*6)
    r=f(n)
    x=(osc(r,t)+.18*osc(r*2.008,t+.00007)*np.exp(-26*t))*env(t,.0018,d)
    x+=.25*osc(r*4.05,t)*env(t,.0007,.026)+.045*noise(t,4000,650)*env(t,.0003,.012)
    put(s,x,v,p,.38)

def keys(s,notes,v=.05,d=.29):
    for i,m in enumerate(notes):
        t=time(d*5)
        r=f(m)
        x=osc(r,t,.62*np.exp(-12*t)*osc(2*r,t))+.4*osc(r*1.002,t,.23)
        x+=.1*osc(3*r,t)*np.exp(-12*t)
        put(s+.009*i,x*env(t,.006,d),v,-.41+i*.19,.24)

def bass(s,n,length,vol=.24):
    r=f(n)
    t=time(length)
    ph=2*pi*r*t+.45*(1-np.exp(-t*65))
    x=np.sin(ph)+.43*np.sin(ph*2)+.2*np.sin(ph*3)*np.exp(-t*9)+.06*np.sin(ph*5)*np.exp(-t*25)
    x*=env(t,.003,.43)*np.minimum(1,(length-t)/.041)
    put(s,x,vol,-.03)

def kick(s,v=.35):
    t=time(.32)
    ph=2*pi*(54*t+2.62*(1-np.exp(-t*55)))
    x=(np.sin(ph)+.1*np.sin(ph*2))*env(t,.00065,.082)
    x+=.09*noise(t,2400,650)*env(t,.0001,.005)
    put(s,x,v)

def rim(s,v=.14):
    t=time(.169)
    x=(osc(202,t)+.29*osc(414,t)+.16*osc(723,t))*env(t,.0008,.032)
    x+=.64*noise(t,5400,650)*env(t,.0006,.027)
    x+=.4*noise(t,2500,960)*env(np.maximum(0,t-.009),.0005,.022)
    put(s,x,v,-.11,.14)

def brush(s,v=.04,d=.021,p=.29):
    t=time(.25)
    x=noise(t,10800,5600)*env(t,.002,d)
    put(s,x,v,p,.085)

def swish(s,secs,p1,p2,v=.056):
    t=time(secs)
    u=t/secs
    a=np.sin(u*pi)**2.55
    x=(noise(t,750,190)+.25*noise(t,3400,1400))*a
    put(s,x,v,p1+(p2-p1)*u,fx=True)

def click(s,p=0,v=.147,sp=1.0,release=True):
    for delay,amp,k in [(0,v,sp),(.008,v*.42,sp*1.28),(.069,v*.56,sp*1.43)]:
        if delay>.02 and not release: continue
        t=time(.049)
        x=(osc(1030*k,t)+.45*osc(2330*k,t)+.66*osc(520*k,t))*env(t,.00024,.0045)
        x+=.6*noise(t,7800,2500)*env(t,.00015,.0027)+.45*noise(t,1700,450)*env(t,.00025,.005)
        put(s+delay,x,amp,p,fx=True)

def pop(s,p,r=425,v=.106):
    t=time(.109)
    ph=r*2*pi*(t+.014*np.exp(-t*32))
    x=(np.sin(ph)+.14*np.sin(2*ph))*env(t,.0013,.019)
    put(s,x,v,p,fx=True)

def shine(s,ns,v=.068):
    for i,m in enumerate(ns):
        t=time(1.7)
        r=f(m)
        x=osc(r,t)+.41*osc(r*1.005,t)+.25*osc(2*r,t)*np.exp(-12*t)
        put(s+.083*i,x*env(t,.0035,.31),v,-.18+.125*i,fx=True)

# Fifteen short bars in E flat, the last cadence is shortened to hit the save cue.
# Each row contains the bass, Rhodes voicing and a syncopated upper line.
score=[
  (39,[55,58,62,65],[(0,70),(.5,72),(1.5,74),(2.25,77),(3,74)]),
  (36,[55,58,62,63],[(.5,70),(1,67),(1.75,65),(2.5,63)]),
  (41,[56,60,63,67],[(0,65),(1,68),(1.5,67),(2.5,65),(3.5,70)]),
  (32,[55,58,60,63],[(0,72),(.75,75),(2,79),(3.5,77)]),
  (31,[53,56,59,62],[(.5,74),(1,71),(2.5,68),(3,67)]),
  (36,[55,58,62,63],[(0,67),(.5,70),(1,72),(2,63),(2.75,67),(3.5,70)]),
  (41,[56,60,63,67],[(0,72),(.5,75),(1.5,77),(2.5,75),(3,72)]),
  (34,[53,56,60,62],[(.5,70),(1,68),(1.75,65),(2.5,62),(3.5,65)]),
  (39,[55,58,62,65],[(0,67),(.75,70),(1.5,74),(2.5,75),(3,77)]),
  (32,[55,58,60,63],[(0,79),(1,75),(1.5,72),(2.25,70),(3,67)]),
  (31,[53,56,59,62],[(.5,65),(1,68),(2,71),(3,74),(3.5,77)]),
  (36,[55,58,62,63],[(0,75),(1.5,72),(2,70),(2.75,67)]),
  (41,[56,60,63,67],[(0,68),(.5,70),(1.5,72),(2.25,75),(3,72)]),
  (34,[53,56,60,62],[(.5,70),(1,68),(1.75,65),(2.5,62),(3.5,65)]),
  (39,[55,58,62,65],[(0,67),(.5,70),(1.0,74),(1.5,77)]),
]
def swing(b):
    return beat*b+(.018 if b%1==.5 else 0)

for i,(root,chord,line) in enumerate(score):
    start=3+4*beat*i
    def at(b): return start+swing(b)
    thin=i in [3,8,11,14]
    keys(at(0),chord,.043,.37)
    keys(at(1.5),chord,.031,.145)
    if i!=14: keys(at(2.75 if i%2 else 3),chord,.041,.18)
    for ix,(b,m) in enumerate(line):
        mallet(at(b),m,.129 if b%1==0 else .101,.095+.17*np.sin(i+2*ix),.19 if ix==len(line)-1 else .123)
    bass(at(0),root,.45)
    bass(at(1.5),root+12,.163,.155)
    if i!=14:
        bass(at(2.5 if i%2 else 2.25),root+7,.263,.184)
        bass(at(3.5),score[i+1][0]+(1 if i%2 else -1),.16,.149)
    for b in [0,2.5] if not thin else [0]:
        kick(at(b))
    if i in [2,6,9,13]: kick(at(1.75),.22)
    if i!=14:
        rim(at(1)+.008,.126)
        rim(at(3)+.008,.151)
    for q in range(4 if i==14 else 8):
        if thin and q%2==0: continue
        brush(at(q*.5)+rng.uniform(-.006,.006),.034 if q%2 else .018,.063 if q==7 and i%3==2 else .022)
    if i in [2,5,8,13]:
        for j in range(3):
            rim(at(3.25+j*.25),.038+.009*j)

# Pickup and last suspended shutter.
keys(1.49,[55,58,62,65],.038,.44)
for i,m in enumerate((55,62,67,70,74,77)):
    mallet(1.495+i*.103,m,.118,-.41+.15*i,.148)
for i in range(3): brush(2.38+i*.208,.03+.007*i)
kick(28.5,.27)
bass(28.5,39,.85,.206)
keys(28.50,[51,58,62,67,72],.058,.52)
mallet(28.51,75,.127,.09,.34)

# Four principal mice and the smaller pointers.
click(.18,-.24,.17,.89,False)
swish(.265,.62,-.29,.27,.026)
click(.89,.24,.152,1.16)
swish(1.09,.72,-.12,.44,.078)
click(1.455,0,.169,.88)
for i in range(15):
    pop(1.49+.037*i+rng.uniform(0,.019),rng.uniform(-.8,.8),310+i*31,.086-i*.0025)
for s,p in [(2.245,-.45),(2.52,.33),(2.71,-.22),(3.20,.13),(3.78,-.18),(4.32,.33),(5.13,-.57),(6.14,.36),(7.16,-.28),(8.22,-.31),(9.68,.54),(10.7,-.15),(12.30,.23),(13.18,-.26),(14.54,.26),(15.65,.39),(17.42,-.52),(18.27,.24),(19.08,-.33),(20.58,.43),(21.65,.03),(22.16,-.3),(23.26,-.4),(24.73,.42),(25.58,-.33),(26.52,.31),(27.85,.04)]:
    click(s,p,.142,rng.uniform(.77,1.32))
for s,sec,a,b in [(2.81,.55,-.55,.45),(4.61,.38,.22,-.33),(7.56,.68,.19,-.58),(10.34,.43,-.52,.54),(12.64,.54,-.52,.31),(15.18,.53,.57,-.42),(17.60,.63,.31,-.53),(19.73,.37,-.09,.33),(22.56,.66,-.35,.62),(24.95,.54,.38,-.34),(26.91,.79,-.63,.15),(27.25,.57,.67,-.05)]:
    swish(s,sec,a,b,.052 if sec>.48 else .036)
for s,n in [(5.41,5),(6.61,4),(8.57,3),(9.86,3),(11.06,6),(11.89,5),(13.51,5),(14.74,4),(16.03,5),(16.91,5),(18.51,8),(20.19,3),(21.83,4),(23.519,2),(24.1,2),(25.67,6),(26.32,4)]:
    for i in range(n):
        x=s+i*(.097 if n>=5 else .132)
        p=(i/max(n-1,1)-.5)*.95
        if s in (5.41,6.61,21.83): click(x,p,.079,rng.uniform(.59,1.13),False)
        else: pop(x,p,365+75*i,.079)
shine(7.28,[68,72],.041)
shine(17.39,[70,75],.043)
shine(28.23,[70,74,75],.088)
click(28.16,.02,.16,.91)

for delay,level in [(.043,.24),(.071,.19),(.125,.155),(.2083,.21),(.3125,.26),(.48,.11),(.625,.105),(.84,.07)]:
    k=round(delay*rate)
    music[k:]+=send[:-k,::-1]*level

def save(name,x):
    x=x.copy()
    x[-17520:]*=np.linspace(1,0,17520)[:,None]
    print(name, 'peak dB',round(20*np.log10(np.max(np.abs(x))),2),'rms dB',round(10*np.log10(np.mean(x*x)),2))
    assert np.max(np.abs(x))<1
    with wave.open(str(out/name),'wb') as w:
        w.setparams((2,2,rate,0,'NONE','NONE'))
        w.writeframes(np.rint(x*32767).astype('<i2').tobytes())
    with wave.open(str(out/name),'rb') as w:
        assert w.getnchannels()==2 and w.getframerate()==rate and w.getnframes()==N

save('mix.wav',.874*np.tanh(2.24*(music+foley)))
save('sfx.wav',.874*np.tanh(2.24*foley))
