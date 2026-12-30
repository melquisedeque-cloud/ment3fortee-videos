# Trilha original: balanco de mar em 6/8, Si menor abrindo para Re maior, ukulele e sinos. uso: trilha.py TEMPOS.json SAIDA.wav
import numpy as np, sys, json, math
from scipy.io import wavfile
from scipy.signal import fftconvolve
A=json.load(open(sys.argv[1])); T=[x['inicio'] for x in A]; D=math.ceil((A[-1]['fim']+3.3)*30)/30
R=44100;N=int(R*D);L=np.zeros(N+R*6);rs=np.random.RandomState(31);e=60/168; bar=6*e
f=lambda m:440*2**((m-69)/12)
def put(x,t,g):
    i=int(max(0,t)*R)
    if i<N: x=x[:len(L)-i];L[i:i+len(x)]+=g*x
def uke(m,d=1.3):
    t=np.arange(int(d*R))/R
    return sum(np.sin(2*np.pi*f(m)*k*t+k)*np.exp(-t*(2.4+1.5*k))/k**1.15 for k in range(1,8))*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.1)
def sino(m,d=2.0):
    t=np.arange(int(d*R))/R
    return (np.sin(2*np.pi*f(m)*t)*np.exp(-t*2.6)+.3*np.sin(2*np.pi*f(m)*2.76*t)*np.exp(-t*7))*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.2)
def pad(m,d):
    t=np.arange(int(d*R))/R;v=np.sin(np.pi*t/d)**.6
    return v*(np.sin(2*np.pi*f(m)*t)+np.sin(2*np.pi*f(m)*1.004*t+1)+.2*np.sin(4*np.pi*f(m)*t))
def bx(m,d=1.0):
    t=np.arange(int(d*R))/R
    return (np.sin(2*np.pi*f(m)*t)+.4*np.sin(4*np.pi*f(m)*t))*np.exp(-t*2.6)*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.1)
Bm,G,D_,As,Em,F_=(35,59,62,66,71),(43,59,62,67,71),(38,57,62,66,69),(45,57,61,64,69),(40,59,64,67,71),(42,57,61,66,69)
ch=[Bm,G,Em,F_,Bm,D_,G,As,D_,G,D_,As,D_,D_]
rng=np.random.RandomState(12)
for i in range(int(D/bar)+1):
    c=ch[min(i,len(ch)-1)]; t0=i*bar; viva=t0>T[4]-.4; fim=t0+bar>T[-1]+1.2
    if t0>D-1: break
    for m in c[1:4]: put(pad(m,bar+.7),t0-.2,.045)
    put(bx(c[0]+(12 if c[0]<40 else 0),1.4),t0,.30)
    if fim:
        for j,m in enumerate(c[1:]): put(uke(m,2),t0+j*.05,.10)
        continue
    put(bx(c[0]+(12 if c[0]<40 else 0)+(7 if viva else 0),.9),t0+3*e,.17)
    for q,k in enumerate((1,2,3,4,3,2) if viva else (1,3,2,4,2,3)): put(uke(c[k]+(0),1.1),t0+q*e,.10 if q%3 else .13)
    if viva:
        for q in (0,2,3,5):
            put(sino(int(rng.choice([m for m in range(74,87) if m%12 in ({x%12 for x in c} if q in(0,3) else {2,4,6,9,11})])),1.2),t0+q*e,.07)
        for q in (1,2,4,5): n=rs.randn(int(.05*R)); put(np.diff(n,prepend=0)*np.exp(-np.arange(len(n))/R*85),t0+q*e,.014)
# mar ao fundo e uma onda em cada crista
def onda(d,p,s):
    n=int(d*R); x=np.convolve(rs.randn(n),np.ones(s)/s**.5,'same'); u=np.arange(n)/n
    return x*np.where(u<p,(u/p)**2,((1-u)/(1-p))**2)
for k in range(int(D/3)+1): put(onda(4,.5,14),k*3-.5,.012)
TC=[T[1]+1.1,T[2]+2.15,T[3]+1.5,T[5]+.45,T[5]+1.75,T[5]+2.9,T[6]+1.0]
for i,t in enumerate(TC): put(onda(1.5,.45,7),t-.7,.055); put(sino([71,71,73,74,76,78,81][i],1.6),t,.13)
put(onda(.5,.25,10),T[4]+.1,.09)
for j,m in enumerate((74,78,81,86,90)): put(sino(m,2.4),T[6]+1.3+j*.11,.11)
for i in range(9): put(onda(.9,.05,22),T[6]+2.3+i*.95,.022)
ir=lambda:rs.randn(int(1.8*R))*np.exp(-np.arange(int(1.8*R))/R*3.4)
o=[]
for _ in range(2):
    w=fftconvolve(L,np.convolve(ir(),np.ones(5)/5,'same'))[:N];w/=np.abs(w).max();o.append(L[:N]/np.abs(L).max()*.8+w*.2)
o=np.stack(o,1);o[-int(1.2*R):]*=np.linspace(1,0,int(1.2*R))[:,None]
wavfile.write(sys.argv[2],R,(np.tanh(o/np.abs(o).max()*1.4)/np.tanh(1.4)*.88*32767).astype(np.int16))
