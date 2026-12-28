import sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R=24000;N=int(8.5*R);t=np.arange(N)/R;rng=np.random.default_rng(12);O=sys.argv[1]
k=Kokoro(O+"/m.onnx",O+"/voices.bin");v=np.zeros(N)
for a,b,s in [(.25,3.1,"Then someone gave it two gaming cards."),(3.9,5.9,"And it learned to see.")]:
    w,_=k.create(s,voice="am_onyx",speed=.88,lang="en-us");w=np.trim_zeros(w);n=int(len(w)*1.064);w=np.interp(np.arange(n)/1.064,np.arange(len(w)),w);print(s,round(n/R,2),"of",round(b-a,2));i=int(a*R);w=w[:N-i];v[i:i+len(w)]+=w
sf.write(O+"/voice.wav",v,R)
f_=np.fft.rfftfreq(N,1/R)+1e-6
band=lambda x,a,b:np.fft.irfft(np.fft.rfft(x)/np.sqrt((1+(a/f_)**4)*(1+(f_/b)**4)),N)
env=lambda *p:np.interp(t,[q[0] for q in p],[q[1] for q in p])
n=rng.standard_normal(N);d=lambda a:np.clip(t-a,0,None);on=lambda a:(t>a)
m=.17*band(n,35,220)*env((0,1.6),(7.2,1),(7.5,.3),(8.5,.2))+.03*band(n,500,2500)*env((0,1),(7.2,1),(7.6,.3),(8.5,.2))      # the tunnel
for a in np.arange(.2,7.2,.72):                                                                                               # rail joints
    for q in(0,.13): m+=on(a+q)*.16*np.exp(-d(a+q)*26)*(np.sin(2*np.pi*88*d(a+q))+.4*band(n,400,1600))
m+=on(2.17)*.5*np.exp(-d(2.17)*45)*(np.sin(2*np.pi*620*d(2.17))+.6*np.sin(2*np.pi*1900*d(2.17)))                              # the card clicks home
u=d(2.3);m+=on(2.3)*.035*np.clip(u*1.2,0,1)*np.sin(2*np.pi*(180*u+130*np.clip(u,0,1.4)**2+364*np.clip(u-1.4,0,None)))*env((0,1),(4,1),(5,.35),(8.5,.2)) # the fans
m+=on(3.45)*.45*np.exp(-d(3.45)*2.2)*np.sin(2*np.pi*(48*d(3.45)))                                                             # the eye opens
for i,f in enumerate((110,164.8,220,277.2,329.6)): m+=.045*np.sin(2*np.pi*f*t+i)*env((0,0),(3.4,0),(4.2,1),(7.2,1.2),(8.3,2.2),(8.5,2)) # and the chord turns major
for a in(122,130,146,156):
    a/=24
    for q,f in((0,1320),(.07,1760)): m+=on(a+q)*.07*np.exp(-d(a+q)*28)*np.sin(2*np.pi*f*d(a+q))                               # each thing it knows
m+=.22*band(rng.standard_normal(N),300,6000)*env((0,0),(7.1,0),(7.5,.8),(8.5,.25))                                            # out into the day
sf.write(O+"/bed.wav",np.clip(m,-1,1),R)
