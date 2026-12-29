# Trem que acha que nao levou nada: a camera corre para tras e cada lona voa, mostrando o que veio junto em 2026.
# uso: cena.py s FOLHA.png t1 t2 ... | cena.py v SAIDA.mp4 quadro_ini quadro_fim
import cairocffi as C, numpy as np, cv2, math, sys, subprocess, random
W,H,F=1080,1920,30
B=60/126*4; D=round(13.6*B*F)/F          # um compasso por tela
A=[i*B for i in range(12)]
def cl(x): return min(1,max(0,x))
def sm(a,b,x):
    x=cl((x-a)/(b-a)); return x*x*(3-2*x)
def back(a,b,x):
    x=cl((x-a)/(b-a))-1; return 1+x*x*(2.7*x+1.7)
def mix(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))
def hx(h): return tuple(int(h[i:i+2],16)/255 for i in(0,2,4))
INK=hx('1d2350'); HOT=hx('e23d0c'); CREAM=hx('fffaf0')
V0=1050; TS=A[10]+.1; TE=A[11]+1.5       # freia entre TS e TE
def S(t):
    if t<=TS: return V0*t
    u=min(t,TE)-TS; d=TE-TS; return V0*TS+V0*(u-u*u/(2*d))
STOP=S(TE)
WX=[-575,-1140,-1705]                    # centro dos vagoes
TR=[A[4]+.12,A[5]+.12,A[6]+.12]          # lona voa
BR0,BR1=S(A[7]-.1)+100,S(A[10])-200      # viaduto (coordenada do mundo)
# camera: tempo, x, zoom, y do trilho
K=[(0,40,1.30,1455),(A[1],40,1.36,1465),(A[1]+.45,190,1.12,1440),(A[2],230,1.12,1440),(A[2]+.45,20,1.22,1450),(A[3],0,1.26,1450),
(A[3]+.45,-60,1.42,1470),(A[4]-.3,-80,1.42,1470),(A[4]+.18,WX[0],1.36,1450),(A[5]-.2,WX[0]-30,1.46,1460),(A[5]+.2,WX[1],1.36,1450),(A[6]-.2,WX[1]-30,1.46,1460),
(A[6]+.2,WX[2],1.36,1450),(A[7]-.15,WX[2]-20,1.46,1460),(A[7]+.75,-800,.415,1260),(A[8],-800,.43,1260),(A[9]-.1,-790,.40,1250),(A[9]+.6,-430,.66,1330),(A[10]-.1,-330,.72,1340),(A[10]+.9,0,.96,1440),(D,0,1.0,1445)]
def cam(t):
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            u=sm(a[0],b[0],t) if b[0]-a[0]<1 else cl((t-a[0])/(b[0]-a[0])); return [p+(q-p)*u for p,q in zip(a[1:],b[1:])]
    return K[-1][1:]
def lin(c,x0,y0,x1,y1,st):
    g=C.LinearGradient(x0,y0,x1,y1)
    for o,col in st: g.add_color_stop_rgba(o,*(col if len(col)==4 else (*col,1)))
    c.set_source(g)
def ell(c,x,y,a,b,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(max(a,.01),max(b,.01)); c.new_path(); c.arc(0,0,1,0,7); c.restore()
def E(c,x,y,a,b,col,rot=0,al=1): ell(c,x,y,a,b,rot); c.set_source_rgba(*col,al); c.fill()
def rr(c,x,y,w,h,r):
    c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def poly(c,*p): c.new_path(); [c.line_to(*q) for q in p]; c.close_path()
def font(c,sz): c.select_font_face("Poppins",C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD); c.set_font_size(sz)
def label(c,s,x,y,sz,col):
    font(c,sz); w=c.text_extents(s)[4]; c.move_to(x-w/2,y); c.set_source_rgb(*col); c.show_text(s)
def cloud(c,x,y,s,col,al=1):
    c.push_group(); c.set_source_rgb(*col)
    for dx,dy,r in((-90,10,48),(-35,-18,66),(38,-10,58),(95,14,42)): c.new_path(); c.arc(x+dx*s,y+dy*s,r*s,0,7); c.fill()
    rr(c,x-135*s,y+8*s,270*s,48*s,24*s); c.fill(); c.pop_group_to_source(); c.paint_with_alpha(al)
def eye(c,x,y,r,lx,ly,lid,ink=INK):
    E(c,x,y,r,r*1.2,(1,1,1)); E(c,x+lx*r*.42,y+ly*r*.4,r*.58,r*.7,ink); E(c,x+lx*r*.42+r*.2,y+ly*r*.4-r*.26,r*.2,r*.22,(1,1,1))
def wheel(c,x,r,rot,col):
    E(c,x,-r,r,r,hx('2a2f5c')); E(c,x,-r,r*.76,r*.76,col); c.set_source_rgb(*hx('2a2f5c')); c.set_line_width(r*.16)
    for i in range(3):
        a=rot+i*math.pi/3; c.new_path(); c.move_to(x-r*.8*math.cos(a),-r-r*.8*math.sin(a)); c.line_to(x+r*.8*math.cos(a),-r+r*.8*math.sin(a)); c.stroke()
    E(c,x,-r,r*.26,r*.26,hx('ffd257'))
def loco(c,t,hap,look):
    b=5*abs(math.sin(t*11))*(1 if t<TE else .25); rot=S(t)/70
    c.save(); c.translate(0,-b)
    poly(c,(262,-150),(345,-34),(262,-34)); c.set_source_rgb(*hx('ffb52e')); c.fill()
    c.set_source_rgb(*hx('c97b12')); c.set_line_width(7)
    for i in range(3): c.new_path(); c.move_to(272+18*i,-130+28*i); c.line_to(272+18*i,-38); c.stroke()
    rr(c,-270,-140,548,62,18); c.set_source_rgb(*hx('28307a')); c.fill()
    # chamine
    poly(c,(168,-330),(152,-438),(248,-438),(232,-330)); c.set_source_rgb(*hx('28307a')); c.fill(); rr(c,140,-462,120,36,14); c.set_source_rgb(*hx('ffb52e')); c.fill()
    E(c,60,-352,44,36,hx('ffb52e')); 
    rr(c,-120,-350,402,226,92); lin(c,0,-350,0,-124,[(0,hx('35d0c3')),(.55,hx('12a9a5')),(1,hx('0b7f88'))]); c.fill()
    rr(c,-60,-338,270,20,10); c.set_source_rgba(1,1,1,.35); c.fill()
    # cabine
    rr(c,-272,-452,196,330,20); lin(c,-272,0,-76,0,[(0,hx('f0613a')),(1,hx('ff8354'))]); c.fill()
    rr(c,-236,-412,124,120,18); c.set_source_rgb(*hx('fff3c4')); c.fill(); rr(c,-300,-490,252,52,24); c.set_source_rgb(*hx('28307a')); c.fill()
    label(c,"2026",-174,-190,58,CREAM)
    E(c,284,-262,26,30,hx('ffe27a'))
    # rosto
    bl=.1 if (t%2.9)<.1 and t>1 else 1
    for q in(-1,1):
        x=78+q*62; c.save(); c.translate(x,-250); c.scale(1,bl); eye(c,0,0,42,look,.35*(1-hap)-.1*hap,0); c.restore()
        if hap<.5: # palpebra cansada
            c.save(); ell(c,x,-250,45,53); c.clip(); c.rectangle(x-50,-310,100,34*(1-hap*2)+8); c.set_source_rgb(*hx('0d8f90')); c.fill(); c.restore()
        c.set_source_rgb(*INK); c.set_line_width(11); c.set_line_cap(C.LINE_CAP_ROUND); i,o=-318-6*hap,-300-22*hap
        c.new_path(); c.move_to(x-q*30,i); c.line_to(x+q*32,o); c.stroke()
        E(c,78+q*122,-192,24,15,hx('ff6f61'),0,.25+.4*hap)
    c.set_source_rgb(*INK)
    if hap>.5:
        k=(hap-.5)*2; c.new_path(); c.move_to(34,-184); c.curve_to(48,-184+58*k,108,-184+58*k,122,-184); c.close_path(); c.fill(); E(c,78,-152,18,7*k,hx('ff7a6b'))
    else:
        c.set_line_width(11); c.new_path(); c.move_to(42,-160); c.curve_to(62,-188*(1-hap*.2),94,-188*(1-hap*.2),114,-160); c.stroke()
    c.restore()
    for x in(-190,-50,90): wheel(c,x,72,rot,hx('ff8354'))
    wheel(c,215,48,rot*1.5,hx('ff8354'))
    a=rot; c.set_source_rgb(*hx('ffd257')); c.set_line_width(17); c.new_path(); c.move_to(-190+38*math.cos(a),-72+38*math.sin(a)); c.line_to(90+38*math.cos(a),-72+38*math.sin(a)); c.stroke()
def tarp(c,t,tr,col):
    u=(t-tr)/.75
    if u>=1: return
    c.save()
    if u>0: c.translate(-560*u,-420*u+120*u*u); c.translate(0,-370); c.rotate(-1.5*u); c.scale(1+.15*u,1-.35*u); c.translate(0,370)
    w=lambda k:9*math.sin(t*15+k)
    c.new_path(); c.move_to(-262,-222); c.curve_to(-250,-330,-215+w(0),-470,-90,-478+w(1)); c.curve_to(-20,-505,60,-500,110,-476+w(2)); c.curve_to(215+w(3),-460,250,-330,262,-222)
    for i in range(6): x=262-524*(i+.5)/6; c.curve_to(x+40,-190+w(i),x-10,-190+w(i),262-524*(i+1)/6,-222)
    c.close_path(); lin(c,0,-500,0,-200,[(0,mix(col,(1,1,1),.25)),(1,mix(col,(0,0,.2),.12))]); c.fill()
    c.set_source_rgba(1,1,1,.25); c.set_line_width(6)
    for x in(-130,0,130): c.new_path(); c.move_to(x*.6,-485); c.curve_to(x*.9,-400,x*1.1+w(x),-320,x*1.25,-215); c.stroke()
    label(c,"?",0,-290,150,CREAM); c.restore()
def cargo(c,i,t):
    u=t-TR[i]
    if i==0:   # dia ruim: a chuva passa e vira arco-iris
        k=sm(.35,1.15,u)
        if k>0:
            for j,h in enumerate(('ff5a5a','ffa63d','ffe04a','4fcf7a','3fa9f5','8d6bf0')):
                c.new_path(); c.arc(0,-240,228-20*j,math.pi,math.pi*(1+k)); c.set_source_rgb(*hx(h)); c.set_line_width(21); c.stroke()
        for j in range(16):
            q=(t*2.2+j*.37)%1; E(c,-120+j*16,-330+95*q,4,13,hx('3f8fe0'),0,(1-k)*(1-q))
        x=60*k; cloud(c,x,-350+8*math.sin(t*4)+30*k,1.05-.2*k,mix(hx('7c86b8'),(1,1,1),k))
        for q in(-1,1):
            E(c,x+q*30,-350+30*k,8,11,INK); E(c,x+q*52,-332+30*k,12,7,hx('ff8a8a'),0,.7*k)
        c.set_source_rgb(*INK); c.set_line_width(7); c.new_path(); y=-326+30*k; d=-14+30*k; c.move_to(x-16,y); c.curve_to(x-8,y+d,x+8,y+d,x+16,y); c.stroke()
    if i==1:   # medo: monstrinho encolhe e aparece a bandeira
        k=back(.45,1.0,u) if u>.45 else 0; r=128-58*k; x=-70*k+(1-min(1,k))*6*math.sin(t*50); y=-225-r*.75; p=hx('7a4fd0')
        q=back(.7,1.25,u) if u>.7 else 0
        if q>0:
            c.set_source_rgb(*hx('8a5a34')); c.set_line_width(13); c.new_path(); c.move_to(110,-230); c.line_to(110,-230-260*q); c.stroke(); yy=-230-260*q; w=10*math.sin(t*10)
            c.new_path(); c.move_to(112,yy); c.curve_to(150,yy-20+w,185,yy+22-w,232,yy+w); c.line_to(222,yy+88+w); c.curve_to(180,yy+108-w,150,yy+68+w,112,yy+90); c.close_path(); c.set_source_rgb(*hx('ff7a2e')); c.fill()
            c.new_path()
            for j in range(10): a=-math.pi/2+j*math.pi/5; d=(28,12)[j%2]; c.line_to(168+d*math.cos(a),yy+45+d*math.sin(a))
            c.close_path(); c.set_source_rgb(*CREAM); c.fill()
        for s in(-1,1): poly(c,(x+s*r*.35,y-r*.8),(x+s*r*.75,y-r*1.4),(x+s*r*.78,y-r*.55)); c.set_source_rgb(*hx('ffd257')); c.fill()
        c.new_path()
        for j in range(44): a=j*math.pi/22; d=r*(1.08 if j%2 else .96)+2*math.sin(t*9+j); c.line_to(x+d*math.cos(a),y+d*math.sin(a))
        c.close_path(); c.set_source_rgb(*p); c.fill(); E(c,x,y+r*.35,r*.6,r*.45,mix(p,(1,1,1),.3))
        for s in(-1,1): eye(c,x+s*r*.36,y-r*.15,r*.25,.9*min(1,k),-.2,0)
        c.set_source_rgb(*INK)
        if k<.5:
            c.new_path(); c.arc(x,y+r*.42,r*.34,math.pi,0); c.close_path(); c.fill()
            for s in(-1,0,1): poly(c,(x+s*r*.2-10,y+r*.42),(x+s*r*.2,y+r*.26),(x+s*r*.2+10,y+r*.42)); c.set_source_rgb(1,1,1); c.fill()
        else: E(c,x,y+r*.38,r*.09,r*.11,INK)
    if i==2:   # quem ficou do lado
        k=sm(.2,.65,u)
        for s,col,be in((-1,hx('ffb52e'),hx('e8590c')),(1,hx('3fa9f5'),hx('ffb52e'))):
            x=s*(135-57*k); y=-300-10*abs(math.sin(t*7+s)); c.save(); c.translate(x,y); c.rotate(-s*.13*k)
            poly(c,(s*60,20),(s*140,-18),(s*125,48)); c.set_source_rgb(*mix(col,(0,0,.3),.2)); c.fill()
            E(c,0,0,84,92,col); E(c,-s*8,32,56,52,mix(col,(1,1,1),.6)); E(c,s*44,14,30,46,mix(col,(0,0,.3),.15),-s*.35)
            for q in(-1,1): E(c,-s*20+q*22,-34,11,14,INK); E(c,-s*20+q*22+4,-39,4,5,(1,1,1))
            poly(c,(-s*20-13,-14),(-s*20+13,-14),(-s*20,10)); c.set_source_rgb(*be); c.fill()
            for q in(-1,0,1): E(c,q*11,-100+abs(q)*7,7,20,mix(col,(0,0,.3),.12),q*.4)
            c.restore()
        for j in range(3):
            q=u-.55-j*.32
            if q>0:
                y=-425-55*min(q,1.6); s=(1.25 if j==0 else .7)*back(0,.35,q); c.save(); c.translate((0,-75,80)[j]+10*math.sin(t*4+j),y); c.scale(s,s)
                c.new_path(); c.move_to(0,30); c.curve_to(-62,-14,-30,-52,0,-22); c.curve_to(30,-52,62,-14,0,30); c.set_source_rgba(*hx('f0384f'),cl(2.4-q) if t<A[7]+.6 else .0+cl(1-(t-A[7]-.6)*2)); c.fill(); c.restore()
def wagon(c,i,t):
    b=5*abs(math.sin(t*11+1.3*(i+1)))*(1 if t<TE else .25); col=[hx('3f8fe0'),hx('f0466a'),hx('2fb37a')][i]; rot=S(t)/54
    rr(c,240,-104,90,16,8); c.set_source_rgb(*hx('28307a')); c.fill()
    c.save(); c.translate(0,-b)
    if t>TR[i]-.05: cargo(c,i,t)
    rr(c,-250,-250,500,152,20); lin(c,0,-250,0,-98,[(0,mix(col,(1,1,1),.18)),(1,mix(col,(0,0,.25),.18))]); c.fill()
    for x in(-170,-85,0,85,170): rr(c,x-5,-226,10,104,5); c.set_source_rgba(1,1,1,.22); c.fill()
    rr(c,-262,-262,524,30,15); c.set_source_rgb(*mix(col,(0,0,.25),.3)); c.fill()
    tarp(c,t,TR[i],[hx('8a93c9'),hx('9a86c4'),hx('7fa3b8')][i]); c.restore()
    for x in(-160,160): wheel(c,x,54,rot+i,hx('ffd257') if 0 else mix(col,(1,1,1),.25))
def frame(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(s); cx,z,by=cam(t); sc=S(t); v=.12*sm(A[4],A[7],t)+.88*sm(A[7],A[8]+.6,t); hap=.55*sm(A[7],A[7]+.8,t)+.45*sm(A[8],A[8]+.6,t); off=sc+cx
    q3=lambda a,b: mix(hx(a),hx(b),v)
    lin(c,0,0,0,1400,[(0,q3('9fb0ee','ff9f86')),(.5,q3('ccd5fa','ffd0a0')),(1,q3('eef0ff','fff2c4'))]); c.paint()
    # sol nascendo
    sy=by-120-300*sm(A[7],A[10],t)-60*sm(A[10],D,t); 
    if v>.13:
        k=sm(A[7],A[8],t)
        c.save(); c.translate(600,sy); c.rotate(t*.10)
        for i in range(14): c.rotate(math.pi/7); poly(c,(0,0),(1500,-150),(1500,150)); g=C.RadialGradient(0,0,100,0,0,1300); g.add_color_stop_rgba(0,1,.97,.7,.34*k); g.add_color_stop_rgba(1,1,.97,.7,0); c.set_source(g); c.fill()
        c.restore(); E(c,600,sy,190,190,hx('ffdf6b'),0,k); E(c,600,sy,150,150,hx('fff0a8'),0,k)
    for i in range(6):
        p=.10+.05*(i%3); x=(i*330-p*off)%1700-300; cloud(c,x,[190,870,300,960,120,800][i],[1.1,.7,.75,.6,.8,.85][i],q3('ffffff','fff4e4'),.85)
    zz=.55+.45*z
    def hills(p,yb,am,fr,ph,col):
        c.new_path(); c.move_to(-20,H)
        for x in range(-20,1121,20): X=(x-540)/zz+p*off; c.line_to(x,by-(yb+am*math.sin(X/fr+ph)+am*.45*math.sin(X/fr*2.3+ph))*zz)
        c.line_to(1120,H); c.close_path(); c.set_source_rgb(*col); c.fill()
    hills(.12,300,70,260,0,q3('a9b6ea','f59a8c')); hills(.25,200,55,210,2,q3('7f94d8','d9748f'))
    def rep(p,step,x0=-700,x1=1800): # indices visiveis numa camada
        a=int((p*off+(x0-540)/zz)//step); b=int((p*off+(x1-540)/zz)//step)+1
        for i in range(a,b): yield i,540+(i*step-p*off)*zz
    hills(.45,120,28,170,1,q3('5f86c4','8a62b0'))
    for i,x in rep(.45,170):
        h=(110+45*((i*7)%5)/4)*zz; y=by-110*zz; col=mix(q3('3f6fae','6d4a9c'),(1,1,1),.05*((i*3)%4)); poly(c,(x-46*zz,y),(x,y-h*1.5),(x+46*zz,y)); c.set_source_rgb(*col); c.fill()
    # mundo do trem
    c.save(); c.translate(540,by); c.scale(z,z); c.translate(-cx,0); xl=cx-560/z; xr=cx+560/z; bt=(H-by)/z+40
    gc,gd=q3('56b58c','62bf6e'),q3('2e7f78','2f8a5c')
    bx0,bx1=BR0-sc,BR1-sc
    if bx1>xl and bx0<xr:  # vale com rio e viaduto
        a,b=max(xl,bx0),min(xr,bx1); c.rectangle(a,-40,b-a,bt+40); lin(c,0,-40,0,bt,[(0,q3('8fb0e8','ffc79a')),(.35,q3('5f9fdc','f59a8c')),(1,q3('2f6fb8','7a5fc0'))]); c.fill()
        r=random.Random(5)
        for i in range(46):
            X=(r.random()*3400-.8*off)%3400+cx-1700; y=420+r.random()*1200
            if a<X<b-120: rr(c,X,y,60+r.random()*150,12,6); c.set_source_rgba(1,.95,.8,.55); c.fill()
        n=int((xl+sc)//330)
        c.rectangle(a,8,b-a,96); c.set_source_rgb(*hx('e9c9a4')); c.fill()
        for i in range(n-1,n+int((xr-xl)/330)+3):
            x=i*330-sc
            if bx0-60<x<bx1-200:
                c.new_path(); c.move_to(x-38,60); c.line_to(x-38,bt); c.line_to(x+38,bt); c.line_to(x+38,300); c.arc(x+165,250,127,math.pi,0); c.line_to(x+330,300); c.line_to(x+330,60); c.close_path(); c.set_source_rgb(*hx('dcb48c')); c.fill()
                rr(c,x-52,280,104,22,8); c.set_source_rgb(*hx('b98662')); c.fill()
        c.rectangle(a,84,b-a,18); c.set_source_rgb(*hx('b98662')); c.fill()
    for a,b in((xl,min(xr,bx0)),(max(xl,bx1),xr)):
        if b>a: c.rectangle(a,0,b-a,bt); lin(c,0,0,0,560,[(0,gc),(1,gd)]); c.fill()
    def on(x,m=0): return x+m<bx0 or x-m>bx1
    def wr(step,p=1.0):
        for i in range(int((xl-300+p*sc)//step),int((xr+300+p*sc)//step)+1): yield i,i*step-p*sc
    # arvores e placas atras do trem
    for i,x in wr(390):
        if on(x,150) and not (abs(x+sc-STOP)<620):
            c.set_source_rgb(*hx('7a4a3a')); c.rectangle(x-13,-230,26,240); c.fill(); g=mix(q3('2f9a86','3fae62'),hx('f2a63a'),.55*((i*5)%3==0))
            for dx,dy,r in((-60,-250,72),(60,-255,70),(0,-330,88)): E(c,x+dx+6*math.sin(t*5+i),dy,r,r,mix(g,(1,1,1),.12 if dy<-300 else 0))
    # fumaca
    for i in range(14):
        u=((t*2.1+i)%14)/14*2.6; born=t-u
        if born<-3: continue
        X=200-(sc-S(born) if born>0 else V0*t-V0*born)*.72-30*u; Y=-480-95*u**.6-25*math.sin(i*2.1); r=(26+58*u**.6); E(c,X,Y,r,r*.92,q3('ffffff','fff6ea'),0,.85*(1-u/2.6)*(1 if t<TE else .8))
    for j,w in enumerate(("viagem","curso","casa nova","dieta")):
        x=S(A[1]+.55+.5*j)+430-sc
        if xl-300<x<xr+300:
            c.set_source_rgb(*hx('8a5a34')); c.rectangle(x-12,-560,24,560); c.fill(); rr(c,x-150,-590,300,104,18); c.set_source_rgb(*hx('fff3d6')); c.fill(); label(c,w,x,-520,50,INK)
    xs=STOP-sc
    if xs<xr+700:   # portal 2027
        for q in(-1,1): c.rectangle(xs+q*395-17,-560,34,570); c.set_source_rgb(*hx('8a4fc0')); c.fill(); E(c,xs+q*395,-572,30,30,hx('ffd257'))
        rr(c,xs-400,-625,800,120,30); c.set_source_rgb(*hx('6a2fb0')); c.fill(); label(c,"2027",xs,-530,104,hx('ffe27a'))
        for i in range(9):
            x=xs-352+i*88; w=7*math.sin(t*5+i); poly(c,(x-32,-505),(x+32,-505),(x+w,-440)); c.set_source_rgb(*hx(('ff7a2e','ffe04a','35d0c3')[i%3])); c.fill()
    # trilhos
    for i,x in wr(74): rr(c,x-20,-4,40,26,6); c.set_source_rgb(*hx('7a4a3a')); c.fill()
    c.rectangle(xl,-8,xr-xl,12); c.set_source_rgb(*hx('39407c')); c.fill()
    if t>A[6]-.6:
        c.save(); c.translate(WX[2],0); wagon(c,2,t); c.restore()
    elif xl<WX[2]+350: c.save(); c.translate(WX[2],0); wagon(c,2,t); c.restore()
    for i in(1,0):
        if xl<WX[i]+350 and xr>WX[i]-350 or z<.8: c.save(); c.translate(WX[i],0); wagon(c,i,t); c.restore()
    look=.75*(1-sm(A[1],A[1]+.3,t))*0+.7*sm(A[1],A[1]+.3,t)-1.55*sm(A[3]-.1,A[3]+.2,t)+.95*sm(A[8],A[8]+.5,t)
    if xr>-350: loco(c,t,hap,look)
    # primeiro plano: capim, flores e pedras
    r=random.Random(2)
    for i,x in wr(120,1.25):
        r.seed(i); y=70+r.random()*60
        if on(x,140):
            c.set_source_rgb(*mix(gd,(1,1,.4),.12+.15*r.random()))
            for d in(-.6,-.2,.2,.6): poly(c,(x+d*46-12,y+60),(x+d*110-22,y-46+20*abs(d)),(x+d*46+12,y+60)); c.fill()
            if i%2: E(c,x+20,y-40,17,17,hx(('ff7a9a','ffe04a','ffffff')[i%3])); E(c,x+20,y-40,7,7,hx('ff9a2e'))
    for i,x in wr(260,1.5):
        if on(x,200): r.seed(i+99); y=250+r.random()*130; E(c,x,y,100+60*r.random(),40,mix(gc,gd,.72)); E(c,x+70,y+100,8+20*r.random(),14,mix(gd,(1,1,1),.4))
    c.restore()
    # papel picado no final, vento antes
    r=random.Random(3); fl=sm(A[10]+.5,A[11],t)
    if fl>0:
        for i in range(70):
            x0,y0,sp=r.random()*1100,r.random()*2000,150+r.random()*170; y=(y0+sp*t)%2000-40; x=x0+40*math.sin(t*2+i)
            E(c,x,y,13,8*abs(math.sin(t*5+i))+2,hx(('ff7a2e','ffe04a','35d0c3','8a4fc0','ff5a7a')[i%5]),t*3+i,fl*(.95 if not 360<y<780 else .22))
    text(c,t); s.flush(); a=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4); return cv2.cvtColor(a,cv2.COLOR_BGRA2RGB)
TX=[(["Acha que 2026","foi *em vão?*"],112),(["Você só olhou","o que *faltou.*"],100),(["Faça a sua","*retrospectiva*","*2026.*"],100),(["Olha pra","*trás.*"],124),
(["O dia ruim","que *passou.*"],108),(["O medo que você","*enfrentou.*"],94),(["Quem ficou","do *seu lado.*"],108),(["E *você,* que","não parou."],108),
(["Não foi em vão.","Foi *caminho.*"],102),(["Tudo isso vai","pra *2027.*"],108),(["E você,","o que *leva*","de 2026?"],108)]
def text(c,t):
    for n,(ls,sz) in enumerate(TX):
        a=A[n] if n else 0; b=A[n+1] if n+1<len(TX) else 99
        if t<a or t>=b: continue
        font(c,sz); y=(525 if n==10 else 570)-(len(ls)-1)*sz*.6+sz*.35; k=0; dr=[]
        for l in ls:
            hot=False; ws=[]
            for w in l.split(' '): h=hot or w.startswith('*'); hot=h and not w.endswith('*'); ws.append((w.strip('*'),h))
            sp=sz*.26; adv=[c.text_extents(w)[4] for w,_ in ws]; tot=sum(adv)+sp*(len(ws)-1); x=510-tot/2; assert x>=68 and x+tot<=948,(l,x,x+tot)
            for (w,h),ad in zip(ws,adv): dr.append((x,y,w,h,1 if n==0 else sm(0,.16,t-a-k*.05),ad)); k+=1; x+=ad+sp
            y+=sz*1.18
        c.set_line_join(C.LINE_JOIN_ROUND)
        for ps in(0,1,2):
            for x,y,w,h,p,ad in dr:
                pop=1 if n==0 else .8+.2*p+(.07*math.sin(math.pi*cl((t-a-.12)/.3)) if h else 0)
                if n==0 and h: pop=1+.03*math.sin(t*9)
                c.save(); c.translate(x+ad/2,y-sz*.35); c.scale(pop,pop); c.translate(-ad/2,sz*.35); c.new_path(); c.move_to(0,0); c.text_path(w)
                if ps<2: c.set_source_rgba(*CREAM,(.25,1)[ps]*p); c.set_line_width((38,21)[ps]); c.stroke()
                else: c.set_source_rgba(*(HOT if h else INK),p); c.fill()
                c.restore()
if __name__=='__main__':
    if sys.argv[1]=='s':
        o=[cv2.resize(cv2.cvtColor(frame(float(x)),cv2.COLOR_RGB2BGR),(486,864),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)]))
    else:
        out,a,b=sys.argv[2],int(sys.argv[3]),min(int(sys.argv[4]),round(D*F))
        p=subprocess.Popen(['ffmpeg']+f'-v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 22 -maxrate 5M -bufsize 8M -preset veryfast -threads 1 -pix_fmt yuv420p'.split()+[out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/F).tobytes())
        p.stdin.close(); sys.exit(p.wait())
