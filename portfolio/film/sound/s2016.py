import sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R=24000;N=int(9.0*R);t=np.arange(N)/R;rng=np.random.default_rng(16);O=sys.argv[1]
k=Kokoro(O+"/m.onnx",O+"/voices.bin");v=np.zeros(N)
for a,b,s in [(1.55,4.9,"It made a move nobody expected."),(5.35,8.1,"Eight people wrote one paper.")]:
    w,_=k.create(s,voice="am_onyx",speed=.88,lang="en-us");w=np.trim_zeros(w);n=int(len(w)*1.064);w=np.interp(np.arange(n)/1.064,np.arange(len(w)),w);print(s,round(n/R,2),"of",round(b-a,2));i=int(a*R);w=w[:N-i];v[i:i+len(w)]+=w
sf.write(O+"/voice.wav",v,R)
f_=np.fft.rfftfreq(N,1/R)+1e-6
band=lambda x,a,b:np.fft.irfft(np.fft.rfft(x)/np.sqrt((1+(a/f_)**4)*(1+(f_/b)**4)),N)
env=lambda *p:np.interp(t,[q[0] for q in p],[q[1] for q in p])
n=rng.standard_normal(N);d=lambda a:np.clip(t-a,0,None);on=lambda a:(t>a)
m=.22*band(n,300,6000)*env((0,.8),(.7,.12),(9,.05))+.13*band(n,60,320)*env((0,.4),(1,1),(9,1))+.012*np.sin(2*np.pi*196*t+.6*np.sin(2*np.pi*.3*t))   # a fast, quiet train
u=d(46/24);m+=on(46/24)*.8*np.exp(-u*55)*(np.sin(2*np.pi*1450*u)+.7*np.sin(2*np.pi*2300*u)+.4*np.sin(2*np.pi*520*u))+on(46/24)*.10*np.exp(-u*9)*np.sin(2*np.pi*310*u)  # slate on wood
u=d(2.05);m+=on(2.05)*.32*np.exp(-u*1.6)*np.sin(2*np.pi*(46*u))                                                                                       # what it did to the room
for q,(a,z) in enumerate(((.8,4.7),(4.5,9.0))):                                                                                                        # two chords, held
    for i,f in enumerate((98,146.8,196,246.9,293.7) if q==0 else (110,164.8,220,277.2,329.6,440)): m+=.028*np.sin(2*np.pi*f*t+i)*np.interp(t,(a,a+1.2,z-.7,z),(0,1,1,0 if q==0 else 1.6))
m+=.10*band(rng.standard_normal(N),500,3500)*np.interp(t,(4.2,4.75,5.3),(0,1,0))                                                                       # past the partition
sc=(659.3,880,987.8,1108.7,1318.5)
for i in range(10): a=(158+i*1.6)/24; m+=on(a)*.045*np.exp(-d(a)*7)*np.sin(2*np.pi*sc[i%5]*(1+i//5)*d(a))                                             # the words find each other
m+=.55*band(rng.standard_normal(N),70,900)*env((0,0),(7.7,0),(8.6,.9),(9,1))                                                                          # a jet
sf.write(O+"/bed.wav",np.clip(m,-1,1),R)
