import sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R=24000;N=int(18.0*R);t=np.arange(N)/R;rng=np.random.default_rng(26);O=sys.argv[1]
k=Kokoro(O+"/m.onnx",O+"/voices.bin");v=np.zeros(N)
for a,b,s in [(.4,2.5,"Now it could write software."),(3.3,5.75,"All you had to do was ask."),(5.9,7.3,"So I asked."),(7.5,9.35,"I didn't know Swift."),(9.5,11.2,"So we built one."),(11.25,12.6,"Then another."),(13.25,15.1,"I'm still learning."),(15.35,17.5,"Come see what we made.")]:
    w,_=k.create(s,voice="am_onyx",speed=.88,lang="en-us");w=np.trim_zeros(w);n=int(len(w)*1.064);w=np.interp(np.arange(n)/1.064,np.arange(len(w)),w);print(s,round(n/R,2),"of",round(b-a,2));i=int(a*R);w=w[:N-i];v[i:i+len(w)]+=w
sf.write(O+"/voice.wav",v,R)
f_=np.fft.rfftfreq(N,1/R)+1e-6
band=lambda x,a,b:np.fft.irfft(np.fft.rfft(x)/np.sqrt((1+(a/f_)**4)*(1+(f_/b)**4)),N)
env=lambda *p:np.interp(t,[q[0] for q in p],[q[1] for q in p])
n=rng.standard_normal(N);d=lambda a:np.clip(t-a,0,None);on=lambda a:(t>a); F=24
m=.03*band(n,80,500)+.0*n                                                                                                                 # a quiet room
for a in [(130+i*2)/F for i in range(15)]+list(np.arange(6.8,9.0,.13))+list(np.arange(10.5,11.3,.12)): a+=rng.uniform(-.02,.02); m+=on(a)*.09*np.exp(-d(a)*90)*band(rng.standard_normal(N),1200,5000)*3
for a,c in((230/F,(659.3,987.8,1318.5)),(270/F,(740,1108.7,1480)),(284/F,(880,1318.5)),(292/F,(987.8,1480)),(300/F,(1108.7,1661))):         # one, then another
    for f in c: m+=on(a)*.055*np.exp(-d(a)*3)*np.sin(2*np.pi*f*d(a))
L=300/F
m+=band(rng.standard_normal(N),25,260)*env((0,0),(L-.8,0),(L+.6,.75),(L+1.8,.55),(L+2.7,.05),(18,.0))+.18*band(rng.standard_normal(N),300,2500)*env((0,0),(L-.3,0),(L+.9,1),(L+2.4,.1),(L+2.8,0),(18,0)) # it leaves the ground
u=d(L-.1);m+=on(L-.1)*.5*np.exp(-u*1.1)*np.sin(2*np.pi*(40*u+3*u*u))
chords=((.0,5.3,(110,164.8,220),.6),(5.0,9.1,(87.3,130.8,174.6,220),.8),(8.9,12.2,(98,146.8,196,246.9,293.7),1.),(11.9,15.1,(110,164.8,220,277.2,329.6,440),1.5),(14.8,18.0,(73.4,146.8,220,293.7,370,440,587.3),1.7))
for lo,hi,ch,g in chords:
    for i,f in enumerate(ch): m+=.026*g*(np.sin(2*np.pi*f*t+i)+.3*np.sin(4*np.pi*f*t+i))*np.interp(t,(lo,lo+.9,hi-.5,hi),(0,1,1,0))
for i in range(20): a=14.9+i*.13; m+=on(a)*.022*np.exp(-d(a)*3.5)*np.sin(2*np.pi*(587.3,740,880,1174.7,1480)[i%5]*(1+(i//10))*d(a))        # stars
u=d(16.4);m+=.30*band(rng.standard_normal(N),50,800)*env((0,0),(15.6,0),(16.5,1),(17.6,.1),(18,0)); m*=env((0,.4),(.4,1),(17.0,1),(17.95,0),(18,0))
sf.write(O+"/bed.wav",np.clip(m,-1,1),R)
