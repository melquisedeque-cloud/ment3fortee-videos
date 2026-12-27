# Trilha original: marimba e violao leves em Sol maior, 4/4, 96 bpm. uso: trilha.py TEMPOS.json SAIDA.wav
import numpy as np, sys, json, math
from scipy.io import wavfile
from scipy.signal import fftconvolve
A=[x for x in json.load(open(sys.argv[1]))]; T=[x['inicio'] for x in A]; D=math.ceil((A[-1]['fim']+3.2)*30)/30
R=44100;N=int(R*D);L=np.zeros(N+R*6);rs=np.random.RandomState(8);b=60/96
f=lambda m:440*2**((m-69)/12)
def put(x,t,g):
    i=int(max(0,t)*R)
    if i<N: x=x[:len(L)-i];L[i:i+len(x)]+=g*x
def mar(m,d=1.1):
    t=np.arange(int(d*R))/R
    return (np.sin(2*np.pi*f(m)*t)*np.exp(-t*4.5)+.35*np.sin(2*np.pi*f(m)*3.93*t)*np.exp(-t*16)+.12*np.sin(2*np.pi*f(m)*9.2*t)*np.exp(-t*34))*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.1)
def vio(m,d=2.0):
    t=np.arange(int(d*R))/R
    return sum(np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*(1.3+1.0*k))/k**1.3 for k in range(1,8))*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.15)
def pad(m,d):
    t=np.arange(int(d*R))/R;e=np.sin(np.pi*t/d)**.6
    return e*(np.sin(2*np.pi*f(m)*t)+np.sin(2*np.pi*f(m)*1.004*t+1)+.2*np.sin(4*np.pi*f(m)*t))
G,Em,Cc,Dd,Am,Bm=(43,55,59,62,67),(40,55,59,64,67),(48,55,60,64,67),(50,57,62,66,69),(45,57,60,64,69),(47,54,59,62,66)
ch=[Em,Cc,Am,Dd,Em,Cc,G,Dd,Cc,G,Am,Dd,G,G,G,G]
rng=np.random.RandomState(21); bar=4*b
for i,c in enumerate(ch):
    t0=i*bar
    if t0>=D-1: break
    viva=t0>T[4]-.5; fim=t0+bar>T[-1]+.8
    for m in c[1:4]: put(pad(m,bar+.7),t0-.2,.05)
    put(vio(c[0],2.4),t0,.32); 
    if not fim: put(vio(c[0]+7 if c[0]<46 else c[0],1.6),t0+2*b,.18)
    for q in ([1,1.5,3,3.5] if viva else [1,3]):
        if not fim:
            for j,m in enumerate(c[2:]): put(vio(m,1.0),t0+q*b+j*.012,.07)
    pent=[m for m in range(67,87) if (m-67)%12 in(0,2,4,7,9)]; tons=[m for m in range(67,86) if m%12 in {x%12 for x in c}]
    for q in ([0,.75,1.5,2.5,3] if viva else [0,1.5,3]):
        if fim and q>0: continue
        put(mar(int(rng.choice(tons if q in(0,2.5) else pent))),t0+q*b,.17 if viva else .13)
    if viva and not fim:
        for q in np.arange(0,4,.5): n=rs.randn(int(.05*R)); put(np.diff(n,prepend=0)*np.exp(-np.arange(len(n))/R*90),t0+q*b,.02 if q%1 else .012)
# sons da cena
def pop(t0,m):
    t=np.arange(int(.16*R))/R; put(np.sin(2*np.pi*(f(m)*t+900*t*t))*np.exp(-t*26)*np.minimum(1,t/.002),t0,.22)
for i in range(8):
    pop(T[4]+.55+i*.24,[67,69,71,74,76,79,81,83][i])
    n=rs.randn(int(.12*R)); put(np.convolve(n,np.ones(40)/40,'same')*np.exp(-np.arange(len(n))/R*40),T[4]+1.35+i*.24,.5)
tw=T[5]+.9; n=int(2.1*R); x=rs.randn(n); x=np.diff(np.convolve(x,np.ones(6)/6,'same'),prepend=0)*np.sin(np.pi*np.arange(n)/n)**.6; put(x,tw,.11)
for i,t0 in enumerate((T[6]+.55,T[7]+.45,T[8]+.55,T[9]+.4)):
    for j,m in enumerate((79,83,86,91)): put(mar(m+(0,2,5,0)[i]-(0,0,5,0)[i],1.6),t0+j*.07,.13)
ir=lambda:rs.randn(int(1.8*R))*np.exp(-np.arange(int(1.8*R))/R*3.4)
o=[]
for _ in range(2):
    w=fftconvolve(L,np.convolve(ir(),np.ones(5)/5,'same'))[:N];w/=np.abs(w).max();o.append(L[:N]/np.abs(L).max()*.8+w*.2)
o=np.stack(o,1);o[-int(1.2*R):]*=np.linspace(1,0,int(1.2*R))[:,None]
wavfile.write(sys.argv[2],R,(np.tanh(o/np.abs(o).max()*1.4)/np.tanh(1.4)*.88*32767).astype(np.int16))
