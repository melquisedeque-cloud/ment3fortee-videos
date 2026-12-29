# Trilha original: trenzinho animado em Re maior, 126 bpm, batida de vassourinha, baixo e banjo. uso: trilha.py SAIDA.wav
import numpy as np, sys
from scipy.io import wavfile
from scipy.signal import fftconvolve
R=44100;b=60/126;bar=4*b;D=round(13.6*bar*30)/30;N=int(R*D);L=np.zeros(N+R*6);rs=np.random.RandomState(5)
f=lambda m:440*2**((m-69)/12)
def put(x,t,g):
    i=int(max(0,t)*R)
    if i<N: x=x[:len(L)-i];L[i:i+len(x)]+=g*x
def corda(m,d,br=.5):   # Karplus-Strong
    p=R/f(m);n=int(p);x=rs.uniform(-1,1,n);y=np.zeros(int(d*R));y[:n]=x
    for k in range(n,len(y),n-1):
        q=y[k-n:k-1];z=(br*q+(1-br)*np.roll(q,1))*.994;e=min(len(z),len(y)-k);y[k:k+e]=z[:e]
    r=np.linspace(1,0,int(.05*R));y[-len(r):]*=r;return y
def baixo(m,d=.42):
    t=np.arange(int(d*R))/R;return (np.sin(2*np.pi*f(m)*t)+.35*np.sin(4*np.pi*f(m)*t))*np.exp(-t*5)*np.minimum(1,t/.005)*np.minimum(1,(d-t)/.04)
def vas(d,k):
    n=rs.randn(int(d*R));return np.diff(n,prepend=0)*np.exp(-np.arange(len(n))/R*k)
def bumbo():
    t=np.arange(int(.2*R))/R;return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))/2.2))*np.exp(-t*15)*np.minimum(1,t/.002)
def sanf(m,d):
    t=np.arange(int(d*R))/R;v=2*np.pi*f(m)*t+.05*np.sin(2*np.pi*5.5*t);e=np.minimum(1,t/.06)*np.minimum(1,(d-t)/.12)
    return e*sum(np.sin(k*v)/k**1.2 for k in(1,2,3,4,5))
def apito(t0,d,g):
    t=np.arange(int(d*R))/R;e=np.minimum(1,t/.05)*np.minimum(1,(d-t)/.18);dr=1-.03*np.exp(-t*14)
    x=sum(np.sin(2*np.pi*f(m)*np.cumsum(dr)/R) for m in(74,78,81,83))+.25*np.convolve(rs.randn(len(t)),np.ones(12)/12,'same');put(x*e,t0,g)
Bm,G,Dd,Aa,Em=(47,[62,66,71]),(43,[62,67,71]),(50,[62,66,69]),(45,[61,64,69]),(40,[64,67,71])
ch=[Bm,G,Em,Aa,G,Dd,Em,Aa,Dd,G,Aa,Dd,Dd,Dd]
mel={7:[74,76,78,81],8:[78,78,81,83,81],9:[83,81,78,74,76],10:[76,78,81,85],4:[79,78,74],5:[78,74,69],6:[76,79,83]}
for i,(r,c) in enumerate(ch):
    t0=i*bar; viva=i>=7; fim=i>=12; e=.85 if i<4 else 1
    if i==13: break
    for q in range(16):
        if i==11 and q>=8 or fim: continue
        put(vas(.09 if q%8!=4 else .16,55 if q%4!=2 else 32),t0+q*b/4,(.05 if q%2 else .085)*(2.0 if q%8==4 else 1)*e)
    for q in(0,2) if not fim else (0,): put(bumbo(),t0+q*b,.75*e); put(baixo(r if q==0 else r+7 if r<48 else r-5,.45 if not fim else 1.6),t0+q*b,.5)
    if viva and not fim: put(baixo(r+12,.3),t0+3.5*b,.25)
    pad=[0,1,2,1,0,2,1,2]; o=[r+12]+c if r<48 else c
    for q in range(8 if i!=11 else 4):
        if fim and q>3: break
        put(corda(c[pad[q]]+(12 if viva and q%2 else 0),.7 if not fim else 2),t0+q*b/2*(1 if not fim else .16),.20 if q%2 else .26)
    for q in(1,3):
        if not fim and i>3:
            for m in c: put(corda(m,.22,.6),t0+q*b,.09)
    for k,m in enumerate(mel.get(i,[])):
        put(sanf(m,b*.85),t0+k*bar/len(mel[i]),.045)
for m in(62,66,69,74): put(sanf(m,2.4),12*bar,.03)
# sons da cena
apito(3*bar+.02,.32,.05);apito(3*bar+.42,.75,.05);apito(10*bar+.05,.28,.045);apito(10*bar+.4,.8,.045)
for k in(4,5,6):   # lona
    n=int(.5*R);x=np.convolve(rs.randn(n),np.ones(9)/9,'same')*np.sin(np.pi*np.arange(n)/n)**2;put(x,k*bar+.02,.55)
    for j,m in enumerate((81,86,90)): put(corda(m,1.0),k*bar+.45+j*.06,.13)
for a in(7*bar-.1,):
    n=int(.9*R);x=np.convolve(rs.randn(n),np.ones(16)/16,'same')*np.sin(np.pi*np.arange(n)/n)**2;put(x,a,.6)
for j,m in enumerate((74,78,81,86,90,93)): put(corda(m,1.4),11*bar+1.0+j*.07,.15)
ir=lambda:rs.randn(int(1.0*R))*np.exp(-np.arange(int(1.0*R))/R*6)
o=[]
for _ in range(2):
    w=fftconvolve(L,np.convolve(ir(),np.ones(5)/5,'same'))[:N];w/=np.abs(w).max();o.append(L[:N]/np.abs(L).max()*.85+w*.13)
o=np.stack(o,1);o[-int(1.0*R):]*=np.linspace(1,0,int(1.0*R))[:,None]
wavfile.write(sys.argv[1],R,(np.tanh(o/np.abs(o).max()*1.6)/np.tanh(1.6)*.86*32767).astype(np.int16))
