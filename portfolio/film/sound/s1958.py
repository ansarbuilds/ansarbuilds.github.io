import sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R=24000;N=int(12.5*R);t=np.arange(N)/R;rng=np.random.default_rng(3);O=sys.argv[1]
k=Kokoro("m.onnx","voices.bin")
L=[(.15,1.8,"Can machines think?"),(2.0,6.0,"In nineteen fifty-eight, they promised us one that could."),(6.5,8.0,"It couldn't."),(8.5,10.3,"So the money ran out."),(10.5,12.4,"And everyone moved on.")]
v=np.zeros(N)
for a,b,s in L:
    sp=.88
    while 1:
        w,_=k.create(s,voice="am_onyx",speed=sp,lang="en-us");w=np.trim_zeros(w)
        if len(w)/R*1.064<=b-a or sp>1.2:break
        sp+=.04
    print(s,round(len(w)/R*1.064,2),"of",round(b-a,2),"speed",round(sp,2))
    n=int(len(w)*1.064);w=np.interp(np.arange(n)/1.064,np.arange(len(w)),w)
    i=int(a*R);w=w[:N-i];v[i:i+len(w)]+=w
sf.write(O+"/voice.wav",v,R)
def band(x,a,b):
    f=np.fft.rfftfreq(N,1/R)+1e-6;return np.fft.irfft(np.fft.rfft(x)/np.sqrt((1+(a/f)**4)*(1+(f/b)**4)),N)
def env(*p):return np.interp(t,[q[0] for q in p],[q[1] for q in p])
n=rng.standard_normal(N)
m=.10*sum(np.sin(2*np.pi*f*t+i)*(.7+.3*np.sin(.5*t+i)) for i,f in enumerate((36.7,55,73.4,110)))*env((0,0),(1.5,1),(5.6,1.2),(5.9,.5),(12.5,.9))
m+=.10*band(n,1500,7000)*env((0,.4),(5,.3),(8.4,.4),(8.8,1),(10,.35),(12.5,.15))        # steam
m+=.05*band(n,90,400)*env((0,1),(8.5,1),(12.5,2))
a=t-5.6;m+=np.where((a>0)&(a<.45),band(n,1200,9000)*(rng.random(N//240+1).repeat(240)[:N]>.45)*.55*np.exp(-np.clip(a,0,None)*4),0) # sparks
m+=np.where(a>0,.55*np.sin(2*np.pi*(42*a+5*(1-np.exp(-a*9))))*np.exp(-np.clip(a,0,None)*3.2),0)
x=8.55;d=.95
while x<12.4:                                                                         # the engine, quicker each time
    b=t-x;m+=np.where((b>0)&(b<.6),band(n,120,1400)*.55*np.exp(-np.clip(b,0,None)*9),0);x+=d;d*=.86
w=t-9.9;m+=np.where((w>0)&(w<2.2),.035*sum(np.sin(2*np.pi*f*t) for f in (311,370,466))*np.clip(w*5,0,1)*np.clip((2.2-w)*1.4,0,1),0)
sf.write(O+"/bed.wav",np.clip(m,-1,1),R)
