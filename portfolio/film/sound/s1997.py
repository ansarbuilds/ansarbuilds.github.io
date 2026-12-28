import sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R=24000;N=int(8.5*R);t=np.arange(N)/R;rng=np.random.default_rng(7);O=sys.argv[1]
k=Kokoro(O+"/m.onnx",O+"/voices.bin");v=np.zeros(N)
for a,b,s in [(1.9,3.9,"It learned chess."),(5.7,8.0,"Nothing but chess.")]:
    w,_=k.create(s,voice="am_onyx",speed=.86,lang="en-us");w=np.trim_zeros(w);n=int(len(w)*1.064);w=np.interp(np.arange(n)/1.064,np.arange(len(w)),w);print(s,round(n/R,2),"of",round(b-a,2));i=int(a*R);w=w[:N-i];v[i:i+len(w)]+=w
sf.write(O+"/voice.wav",v,R)
f_=np.fft.rfftfreq(N,1/R)+1e-6
band=lambda x,a,b:np.fft.irfft(np.fft.rfft(x)/np.sqrt((1+(a/f_)**4)*(1+(f_/b)**4)),N)
env=lambda *p:np.interp(t,[q[0] for q in p],[q[1] for q in p])
n=rng.standard_normal(N);d=lambda a:np.clip(t-a,0,None);on=lambda a:(t>a)
m=.07*sum(np.sin(2*np.pi*f*t+i) for i,f in enumerate((55,82.4,110,130.8)))*env((0,.4),(2,1),(8.5,1))        # an uneasy minor chord
m+=.16*band(n,40,170)*env((0,1),(7.2,1),(7.6,2.6),(8.5,2.6))                                                   # engine, then the tunnel
m+=.045*band(rng.standard_normal(N),2200,8000)*env((0,1),(7.2,1),(7.5,.1),(8.5,.1))                            # rain on the roof
drops=np.zeros(N);drops[rng.integers(0,int(7.3*R),420)]=rng.uniform(.3,1,420);m+=1.6*band(drops,900,4200)
for a in np.arange(.4,7.3,1.5):                                                                                # wipers
    for q,g in((0,1),(.62,.7)): m+=on(a+q)*.10*g*band(n,250,1100)*np.exp(-((t-a-q-.16)/.09)**2)
def knock(a,g): return on(a)*g*np.exp(-d(a)*70)*(np.sin(2*np.pi*880*d(a))+.7*np.sin(2*np.pi*1430*d(a))+.5*np.sin(2*np.pi*260*d(a)))
m+=knock(1.80,.42)+knock(5.33,.40)+knock(5.46,.16)+knock(5.56,.08)+knock(7.33,.32)                             # c4; the king goes over; and is stood up again
for a,g in((.5,.1),(1.35,.09),(6.1,.1),(6.9,.09)): m+=on(a)*g*np.exp(-((d(a)-.18)/.12)**2)*np.sin(2*np.pi*(190*d(a)+90*d(a)**2))*.5 # the arm's motors
h=(t>3.0)&(t<3.35);m+=h*.018*(np.sin(2*np.pi*415*t)+np.sin(2*np.pi*523*t))                                     # a horn, streets away
sf.write(O+"/bed.wav",np.clip(m,-1,1),R)
