# Trilha original: violaozinho e marimba em Sol maior, 4/4, compasso de 2 s. uso: trilha.py SAIDA.wav
import numpy as np, sys
from scipy.io import wavfile
from scipy.signal import fftconvolve
R=44100;D=29;N=R*D;L=np.zeros(N+R*5);rs=np.random.RandomState(11)
f=lambda m:440*2**((m-69)/12)
def put(x,t,g):
    i=int(t*R);x=x[:len(L)-i];L[i:i+len(x)]+=g*x
def uke(m,d=1.5):
    t=np.arange(int(d*R))/R
    return sum(np.sin(np.pi*k*.23)*np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*(2.2+1.3*k))/k**1.1 for k in range(1,9))*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.2)
def mar(m,d=1.4):
    t=np.arange(int(d*R))/R
    return (np.sin(2*np.pi*f(m)*t)*np.exp(-t*4)+.3*np.sin(2*np.pi*f(m)*3.95*t)*np.exp(-t*16))*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.2)
def flute(m,d):
    t=np.arange(int(d*R))/R; ph=2*np.pi*f(m)*t+.12*np.sin(2*np.pi*5*t)*np.minimum(1,t/.4)*4*.5
    return (np.sin(ph)+.18*np.sin(2*ph)+.05*np.sin(3*ph))*np.minimum(1,t/.07)*np.minimum(1,(d-t)/.18)
def pad(m,d=2.8):
    t=np.arange(int(d*R))/R;return np.sin(np.pi*t/d)**.8*sum(np.sin(2*np.pi*f(m)*q*t+q*9)for q in(1,1.003,.997))
G,Em,Cc,Dd,Am,Bm=(43,62,67,71,74),(40,59,64,67,71),(36,60,64,67,72),(38,57,62,66,69),(45,60,64,69,72),(47,59,62,66,71)
ch=[G,Cc, Em,Am, Cc,Dd, G,Bm, Cc,G, Am,Dd, G,Cc,G]
mel={0:[(0,74),(1,71)],1:[(0,72),(1,67)],2:[(0,71),(.5,71),(1,71),(1.5,71)],3:[(0,72),(.5,72),(1,72),(1.25,72),(1.5,72)],4:[(1,76),(1.5,79)],5:[(0,78),(1,74)]}
fl={6:[(0,79,1),(1,83,1)],7:[(0,81,.75),(.75,78,1.2)],8:[(0,76,.75),(.75,79,1.2)],9:[(0,83,.5),(.5,81,.5),(1,79,1)],10:[(0,84,1),(1,81,1)],11:[(0,78,.5),(.5,81,.5),(1,86,1)],12:[(0,83,1),(1,86,1)],13:[(0,88,.75),(.75,86,.5),(1.25,83,.75)],14:[(0,79,1)]}
pat=[(0,0),(.25,1),(.5,2),(.75,3),(1,1),(1.25,2),(1.5,3),(1.75,2)]
for b,c in enumerate(ch):
    T=b*2; g=.5+.5*min(1,b/9)
    for m in c[1:4]: put(pad(m-12 if m>66 else m),max(0,T-.3),.035*g)
    if b==14:
        for i,m in enumerate(c): put(uke(m,1.9),T-(-.03*i),.22)
        put(flute(79,.95),T,.11); continue
    put(uke(c[0]+12,1.9),T,.32*g); put(uke(c[0]+12,1),T+1,.2*g)
    for q,j in pat: put(uke(c[1+j]),T+q,(.17 if b>1 else .12)*g*(1.2 if q in(0,1) else 1))
    for q,m in mel.get(b,[]): put(mar(m),T+q,.24)
    for q,m,d in fl.get(b,[]): put(flute(m,d),T+q,.11*g); put(mar(m-12),T+q,.12)
    if b>=8:
        for q in np.arange(0,2,.25):
            n=int(.06*R); put(np.diff(rs.randn(n+1))*np.exp(-np.arange(n)/R*70),T+q,.045 if q%1 else .022)
# despertador suave, sopro, brilho da janela e das flores
for t0 in np.arange(.15,3.4,.8):
    for k in range(4): put(mar(91,.25),t0+k*.08,.035)
n=int(1.3*R); put(np.convolve(rs.randn(n),np.ones(16)/16,'same')*np.sin(np.pi*np.arange(n)/n)**2,8.4,.5)
for t0 in(12.1,16.9,22.9):
    for i,m in enumerate((79,83,86,91)): put(mar(m),t0+i*.07,.13)
for t0 in(18,18.7,19.3,20.1,20.8,21.4): put(mar(95,.8),t0+.15,.07)
ir=lambda:rs.randn(int(1.8*R))*np.exp(-np.arange(int(1.8*R))/R*3.4)
o=[]
for _ in range(2):
    w=fftconvolve(L,np.convolve(ir(),np.ones(5)/5,'same'))[:N];w/=np.abs(w).max();o.append(L[:N]/np.abs(L).max()*.8+w*.2)
o=np.stack(o,1);o[-int(.9*R):]*=np.linspace(1,0,int(.9*R))[:,None]
wavfile.write(sys.argv[1],R,(np.tanh(o/np.abs(o).max()*1.4)/np.tanh(1.4)*.88*32767).astype(np.int16))
