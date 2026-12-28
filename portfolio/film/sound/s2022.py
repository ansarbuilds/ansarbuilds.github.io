import sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R=24000;N=int(11.5*R);t=np.arange(N)/R;rng=np.random.default_rng(22);O=sys.argv[1]
k=Kokoro(O+"/m.onnx",O+"/voices.bin");v=np.zeros(N)
for a,b,s in [(.35,2.9,"And one day, it talked back."),(3.3,7.6,"Within five days, a million people had tried it."),(8.0,11.3,"Then, all at once, it wasn't alone.")]:
    w,_=k.create(s,voice="am_onyx",speed=.88,lang="en-us");w=np.trim_zeros(w);n=int(len(w)*1.064);w=np.interp(np.arange(n)/1.064,np.arange(len(w)),w);print(s,round(n/R,2),"of",round(b-a,2));i=int(a*R);w=w[:N-i];v[i:i+len(w)]+=w
sf.write(O+"/voice.wav",v,R)
f_=np.fft.rfftfreq(N,1/R)+1e-6
band=lambda x,a,b:np.fft.irfft(np.fft.rfft(x)/np.sqrt((1+(a/f_)**4)*(1+(f_/b)**4)),N)
env=lambda *p:np.interp(t,[q[0] for q in p],[q[1] for q in p])
n=rng.standard_normal(N);d=lambda a:np.clip(t-a,0,None);on=lambda a:(t>a)
m=.16*band(n,60,700)*env((0,1.6),(.8,1),(8.0,1),(8.7,.3),(11.5,.3))+.05*band(n,900,4000)*env((0,1),(8.0,.6),(8.6,1.6),(11.5,1))         # a cabin, then the open air
for i in range(19): a=(26+i*2)/24+rng.uniform(-.015,.015); m+=on(a)*.09*np.exp(-d(a)*90)*band(rng.standard_normal(N),1200,5000)*3        # typing
for i in range(8): a=(74+i*2)/24; m+=on(a)*.045*np.exp(-d(a)*22)*np.sin(2*np.pi*(660,740,880,990,880,1100,990,1320)[i]*d(a))             # it answers
sc=(440,554.4,659.3,740,880,987.8,1108.7,1318.5)
for i in range(34): a=4.5+2.4*(i/33)**.75; m+=on(a)*.030*np.exp(-d(a)*6)*np.sin(2*np.pi*sc[(i*5)%8]*(1+(i%3==0))*d(a))                 # screen after screen
for lo,hi,ch in((.2,4.6,(110,164.8,220,261.6)),(4.3,8.4,(87.3,130.8,174.6,220,261.6,349.2)),(8.2,11.5,(110,138.6,164.8,220,277.2,329.6,440,554.4))):
    for i,f in enumerate(ch): m+=.026*(1+.5*(lo>8))*np.sin(2*np.pi*f*t+i+.4*np.sin(2*np.pi*4.6*t+i)*.15)*np.interp(t,(lo,lo+1,hi-.6,hi),(0,1,1,.0 if hi<11 else 1.2))
u=d(8.35);m+=on(8.35)*.40*np.exp(-u*1.5)*np.sin(2*np.pi*44*u)
for i in range(6): a=8.0+i*.17; m+=.30*band(rng.standard_normal(N),80+i*30,900)*np.interp(t,(a,a+.55,a+1.5),(0,1,0))                    # six of them go by
m*=env((0,.5),(.3,1),(11,1),(11.5,.4)); sf.write(O+"/bed.wav",np.clip(m,-1,1),R)
