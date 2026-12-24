import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve
R=44100;D=32;N=R*D;L=np.zeros(N+R*4);rs=np.random.RandomState(1)
f=lambda m:440*2**((m-69)/12)
def put(x,t,g):
    i=int(t*R);x=x[:len(L)-i];L[i:i+len(x)]+=g*x
def piano(m,d=3.5):
    t=np.arange(int(d*R))/R;x=sum(np.sin(2*np.pi*f(m)*k*(1+.0004*k*k)*t)*np.exp(-t*(1+.7*k))/k**1.5 for k in range(1,8));return x*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.3)
def pad(m,d=5):
    t=np.arange(int(d*R))/R;e=np.sin(np.pi*np.minimum(1,t/d))**.8
    return e*sum(np.sin(2*np.pi*f(m)*q*t+p)/a for q,p,a in((1,0,1),(1.003,1,1),(.997,2,1),(2,0,5)))
ch=[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)]*2
mel=[(76,),(72,74),(79,76),(74,71),(76,72),(77,76),(79,84),(83,79)]
for b,c in enumerate(ch):
    g=.55+.06*b
    for m in c: put(pad(m),max(0,b*4-.4),.05*g*(1.3 if m<50 else 1))
    put(piano(c[0]-0,4),b*4,.3*g)
    for i,j in enumerate([1,2,3,2,1,2,3,2]):
        put(piano(c[j]),b*4+i*.5,.13*g)
    for i,m in enumerate(mel[b]): put(piano(m),b*4+(0 if i==0 else 2.5),.2*g)
for z in(13.6,17.6,21.6):
    t=np.arange(R)/R;put(np.sin(2*np.pi*(48*t+5*(1-np.exp(-t*18))))*np.exp(-t*6),z,.55)
    n=np.convolve(rs.randn(R//3),np.ones(40)/40,'same');put(n*np.exp(-np.arange(R//3)/R*14),z,.5)
ir=lambda:rs.randn(int(2.4*R))*np.exp(-np.arange(int(2.4*R))/R*2.6)
o=[]
for _ in range(2):
    w=fftconvolve(L,np.convolve(ir(),np.ones(6)/6,'same'))[:N];w/=np.abs(w).max();o.append(L[:N]/np.abs(L).max()*.75+w*.25)
o=np.stack(o,1);o[-int(1.2*R):]*=np.linspace(1,0,int(1.2*R))[:,None]
wavfile.write('m.wav',R,(np.tanh(o/np.abs(o).max()*1.1)*.9*32767).astype(np.int16))
