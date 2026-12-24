# Trilha original: valsa de caixinha de musica em Mi maior, compasso de 2 s
import numpy as np, sys
from scipy.io import wavfile
from scipy.signal import fftconvolve
R=44100;D=29;N=R*D;L=np.zeros(N+R*5);rs=np.random.RandomState(3)
f=lambda m:440*2**((m-69)/12)
def put(x,t,g):
    i=int(t*R);x=x[:len(L)-i];L[i:i+len(x)]+=g*x
def bell(m,d=2.6):
    t=np.arange(int(d*R))/R
    return sum(a*np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*q) for k,a,q in((1,1,2.0),(2.0,.35,3.2),(3.01,.22,5),(5.4,.12,11)))*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.2)
def pluck(m,d=2.2):
    t=np.arange(int(d*R))/R
    return sum(np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*(1.6+.9*k))/k**1.4 for k in range(1,7))*np.minimum(1,t/.005)*np.minimum(1,(d-t)/.2)
def pad(m,d=2.9):
    t=np.arange(int(d*R))/R;e=np.sin(np.pi*np.minimum(1,t/d))**.7
    return e*sum(np.sin(2*np.pi*f(m)*q*t+p)/a for q,p,a in((1,0,1),(1.003,1,1),(.997,2,1),(2,0,6)))
E,Cm,A,B,Fm,Gm=(40,52,59,64,68),(37,49,56,64,68),(45,52,57,61,69),(47,54,59,63,66),(42,54,57,61,66),(44,52,59,64,68)
ch=[E,Cm,A,B, Gm,A, Fm,B, Cm,A, E,B, A,E,E]
mel=[[(0,80),(2,83)],[(0,85),(1,83),(2,80)],[(0,81),(2,76)],[(0,78)],
[(0,76),(1,80),(2,83)],[(0,85),(2,81)],[(0,81),(1,78),(2,76)],[(0,78),(2,83)],
[(0,88),(1,87),(2,83)],[(0,85),(1,88),(2,90)],[(0,92),(2,88)],[(0,87),(1,85),(2,83)],
[(0,85),(1,83),(2,81)],[(0,80),(2,83)],[(0,88)]]
bt=2/3
for b,c in enumerate(ch):
    g=.5+.5*min(1,b/10); T=b*2
    for m in c[1:4]: put(pad(m),max(0,T-.4),.045*g)
    put(pluck(c[0],2.6),T,.34*g)
    if b<14:
        for q in(1,2):
            for m in c[2:]: put(pluck(m,1.2),T+q*bt,.075*g)
        if b>=8:
            for i in range(6): put(bell(c[2+i%3]+12,1.2),T+i*bt/2,.045)
    for q,m in mel[b]: put(bell(m),T+q*bt,.20*g)
def swish(t0,d,g):
    n=int(d*R); x=np.convolve(rs.randn(n),np.ones(14)/14,'same')*np.sin(np.pi*np.arange(n)/n)**2; put(x,t0,g)
swish(12.2,1.9,.16);swish(22.3,1.9,.16)
for t0 in(14.1,24.2):
    for i,m in enumerate((76,80,83,88)): put(bell(m),t0+i*.06,.15)
for i in range(26): put(bell([88,92,95,100,97][rs.randint(5)],1.2),16+i*.2+rs.rand()*.08,.035)
ir=lambda:rs.randn(int(2.6*R))*np.exp(-np.arange(int(2.6*R))/R*2.3)
o=[]
for _ in range(2):
    w=fftconvolve(L,np.convolve(ir(),np.ones(5)/5,'same'))[:N];w/=np.abs(w).max();o.append(L[:N]/np.abs(L).max()*.74+w*.26)
o=np.stack(o,1);o[-int(1.0*R):]*=np.linspace(1,0,int(1.0*R))[:,None]
wavfile.write(sys.argv[1],R,(np.tanh(o/np.abs(o).max()*1.4)/np.tanh(1.4)*.88*32767).astype(np.int16))
