# Vaso cheio demais: so tres mudas ficam, as outras vao para o jardim, e tudo floresce.
# uso: cena.py TEMPOS.json s FOLHA.png t1 t2 ... | cena.py TEMPOS.json v SAIDA.mp4 quadro_ini quadro_fim
import cairocffi as C, numpy as np, cv2, math, sys, subprocess, random, json
W,H,F=1080,1920,30
TP=json.load(open(sys.argv[1],encoding='utf-8')); A=[x['inicio'] for x in TP]
D=math.ceil((TP[-1]['fim']+3.2)*F)/F
def cl(x): return min(1,max(0,x))
def sm(a,b,x):
    x=cl((x-a)/(b-a)); return x*x*(3-2*x)
def back(a,b,x):
    x=cl((x-a)/(b-a))-1; return 1+x*x*(2.7*x+1.7)
def mix(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))
def hx(h): return tuple(int(h[i:i+2],16)/255 for i in(0,2,4))
INK=hx('17382f'); HOT=hx('d42a5b'); CREAM=hx('fffbe8')
CX,RIM=520,1165                       # centro e borda do vaso
TJ=A[4]+.55                           # primeira muda salta
TW=A[5]+.9                            # regador
TB=[A[6]+.55,A[7]+.45,A[8]+.55]       # cada flor abre na sua fala
TF=A[9]+.2                            # jardim inteiro floresce
R=random.Random(4)
# mudas: x no vaso, inclinacao, comprimento, tipo de folha, destino
KEEP=[(-105,-.30,0),(5,.02,1),(112,.30,2)]
dest=[232,822,150,905,72,985,268,762]
OUT=[]
for i,(dx,ln) in enumerate([(-160,-1.15),(165,1.15),(-130,-.75),(138,.8),(-70,-.5),(72,.55),(-35,-.15),(48,.22)]):
    OUT.append(dict(dx=dx,ln=ln,L=175+R.random()*60,k=i%3,to=(dest[i],1262+R.random()*34+(14 if i%2 else 0)),t0=TJ+i*.24))
def grad(c,x0,y0,x1,y1,st):
    g=C.LinearGradient(x0,y0,x1,y1)
    for o,col in st: g.add_color_stop_rgba(o,*(col if len(col)==4 else (*col,1)))
    c.set_source(g)
def glow(c,x,y,r,col,a):
    if a<.004: return
    g=C.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,*col,a); g.add_color_stop_rgba(.45,*col,a*.35); g.add_color_stop_rgba(1,*col,0)
    c.set_source(g); c.rectangle(x-r,y-r,2*r,2*r); c.fill()
def ell(c,x,y,a,b,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(a,b); c.new_path(); c.arc(0,0,1,0,7); c.restore()
def leaf(c,x,y,ang,L,wd,col,k):
    c.save(); c.translate(x,y); c.rotate(ang)
    c.new_path(); c.move_to(0,0)
    if k==1: c.curve_to(L*.15,-wd*1.3,L*.9,-wd*1.2,L,0); c.curve_to(L*.9,wd*1.2,L*.15,wd*1.3,0,0)
    else: c.curve_to(L*.25,-wd,L*.7,-wd*.9,L,0); c.curve_to(L*.7,wd*.9,L*.25,wd,0,0)
    c.set_source_rgb(*col); c.fill()
    c.set_source_rgba(*mix(col,(1,1,.8),.45),.8); c.set_line_width(2.5); c.move_to(L*.08,0); c.line_to(L*.82,0); c.stroke(); c.restore()
PET=[(hx('ff5f8f'),hx('ffd34d')),(hx('8a6cf0'),hx('fff0a8')),(hx('ff9a1f'),hx('8a4b1e'))]
def flower(c,x,y,r,k,o,t,rot=0):
    if o<=.01: return
    r*=o; p,m=PET[k]; n=(6,5,12)[k]
    c.save(); c.translate(x,y); c.rotate(rot+.06*math.sin(t*1.7+x)+(1-min(1,o))*1.2)
    for ly in(0,1):
        q=mix(p,(1,1,1),.16*ly) if k!=2 else mix(p,hx('ffc93c'),.7*ly)
        for i in range(n):
            a=2*math.pi*(i+.5*ly)/n; d=r*(.60-.16*ly)
            ell(c,d*math.cos(a),d*math.sin(a),r*(.46-.08*ly),r*((.34,.38,.17)[k]-.05*ly),a); c.set_source_rgb(*mix(q,(.35,.05,.25),.12*(1-ly))); c.fill()
    c.arc(0,0,r*.27,0,7); c.set_source_rgb(*m); c.fill()
    c.arc(-r*.06,-r*.07,r*.13,0,7); c.set_source_rgba(1,1,1,.28); c.fill(); c.restore()
def plant(c,x,y,L,lean,droop,he,k,t,ph,lv=1.0):
    """he 0 = murcha, 1 = viva; devolve a ponta"""
    G=[hx('3fa34d'),hx('2f9e6e'),hx('5fae3a')][k]; col=mix(hx('b39a4a'),G,he); st=mix(hx('8f7a3a'),hx('2f7d3e'),he)
    n=16; a=lean+.05*math.sin(t*1.8+ph); P=[(x,y)]; sg=1 if lean>=0 else -1; AN=[]
    for i in range(n):
        u=(i+1)/n; an=a+sg*droop*u*u*1.9+.05*math.sin(t*2.1+ph+u*2)
        x+=L/n*math.sin(an); y-=L/n*math.cos(an); P.append((x,y)); AN.append(an)
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgb(*st); c.set_line_width(9)
    c.new_path(); c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.stroke()
    for j,u in enumerate((.36,.55,.74,.92)):
        i=int(u*n)-1; s=1 if j%2 else -1; an=AN[i]-math.pi/2
        op=.85-.1*j; hang=(1-he)*.75
        la=an+s*op; la+=hang*math.sin(math.pi/2-la)   # folha murcha cai para baixo
        S=(62-9*j)*lv*(.82+.18*he); leaf(c,*P[i+1],la+.06*math.sin(t*2.3+ph+j),S*(1.12 if k==0 else 1),S*(.30,.30,.24)[k],mix(col,(1,1,.6),.10*j),k)
    return P[-1]
def rr(c,x,y,w,h,r):
    c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def cloud(c,x,y,s,a):
    c.push_group(); c.set_source_rgb(1,1,1)
    for dx,dy,r in((-90,10,48),(-35,-18,66),(38,-10,58),(95,14,42)): c.new_path(); c.arc(x+dx*s,y+dy*s,r*s,0,7); c.fill()
    rr(c,x-135*s,y+8*s,270*s,48*s,24*s); c.fill(); c.pop_group_to_source(); c.paint_with_alpha(a)
def pot(c,t,hap):
    sq=.035*math.sin(t*2.4)*(1-.6*hap)+sum(.05*math.exp(-((t-o['t0']-.05)/.09)**2) for o in OUT)
    c.save(); c.translate(CX,1512); c.scale(1+sq*.5,1-sq*.5); c.translate(-CX,-1512)
    ell(c,CX,1514,270,30); c.set_source_rgba(.12,.25,.12,.28); c.fill()
    c.new_path(); c.move_to(CX-212,RIM+50); c.curve_to(CX-205,1330,CX-178,1440,CX-160,1488); c.curve_to(CX-150,1520,CX+150,1520,CX+160,1488); c.curve_to(CX+178,1440,CX+205,1330,CX+212,RIM+50); c.close_path()
    grad(c,CX-215,0,CX+215,0,[(0,hx('e8764a')),(.35,hx('f58f5c')),(1,hx('c2512f'))]); c.fill()
    # borda com o nome
    rr(c,CX-238,RIM-8,476,88,22); grad(c,0,RIM,0,RIM+84,[(0,hx('ffa877')),(1,hx('e2683d'))]); c.fill()
    c.select_font_face("Poppins",C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD); c.set_font_size(54); s="metas 2027"; w=c.text_extents(s)[4]
    c.move_to(CX-w/2,RIM+55); c.set_source_rgb(*CREAM); c.show_text(s)
    # rosto
    ink=hx('4a1c12'); ey=1322; bl=1 if (t%3.7)>.13 or t<1 else .12
    look=8*math.sin(t*.9)*(1-hap)
    for q in(-1,1):
        x=CX+q*72
        ell(c,x,ey,33,40*bl); c.set_source_rgb(1,1,1); c.fill()
        if bl>.5:
            ell(c,x+look*.8,ey-9+5*hap,19,24); c.set_source_rgb(*ink); c.fill(); ell(c,x+look*.8+7,ey-18+5*hap,7,8); c.set_source_rgb(1,1,1); c.fill()
        c.set_source_rgb(*ink); c.set_line_width(10); c.set_line_cap(C.LINE_CAP_ROUND)
        i,o=(-62+4*hap,-42-20*hap); c.new_path(); c.move_to(x-q*28,ey+i-6*(1-hap)); c.curve_to(x-q*8,ey+(i+o)/2-6,x+q*8,ey+(i+o)/2-4,x+q*30,ey+o); c.stroke()
        ell(c,CX+q*128,ey+48,27,17); c.set_source_rgba(1,.32,.32,.22+.4*hap); c.fill()
    m=1390; c.set_source_rgb(*ink)
    if hap>.55:
        k=(hap-.55)/.45; c.new_path(); c.move_to(CX-46,m-8); c.curve_to(CX-32,m+58*k,CX+32,m+58*k,CX+46,m-8); c.close_path(); c.fill()
        ell(c,CX,m+22*k,17,8*k+.1); c.set_source_rgb(*hx('ff7a7a')); c.fill()
    else:
        k=1-hap/.55; c.set_line_width(10); c.new_path(); c.move_to(CX-36,m+14*k); c.curve_to(CX-18,m-22*k,CX-6,m+4,CX+6,m-4*k); c.curve_to(CX+16,m-16*k,CX+28,m-8*k,CX+36,m+14*k); c.stroke()
    # gota de suor
    if hap<.4:
        u=(t*.55)%1; x,y=CX+165-6*u,1262+90*u; a=(1-hap/.4)*math.sin(math.pi*u)
        c.new_path(); c.move_to(x,y-26); c.curve_to(x+22,y+4,x+14,y+22,x,y+22); c.curve_to(x-14,y+22,x-22,y+4,x,y-26); c.set_source_rgba(.45,.80,.97,a); c.fill()
    c.restore()
def can(c,t):
    e=sm(TW-.8,TW-.1,t)*(1-sm(TW+2.3,TW+3.1,t))
    if e<=0: return
    tilt=-.42*sm(TW-.2,TW+.2,t)*(1-sm(TW+2.0,TW+2.4,t)); x=1240-370*e; y=985+6*math.sin(t*3)
    pour=sm(TW,TW+.25,t)*(1-sm(TW+1.9,TW+2.2,t))
    c.save(); c.translate(x,y); c.rotate(tilt); b=hx('3aa6b9')
    c.set_source_rgb(*mix(b,(0,.1,.2),.25)); c.set_line_width(17); c.new_path(); c.arc(78,0,52,-1.4,1.4); c.stroke()
    c.new_path(); c.move_to(-60,20); c.line_to(-168,-66); c.line_to(-150,-84); c.line_to(-60,-28); c.close_path(); c.fill()
    c.new_path(); c.move_to(-186,-52); c.line_to(-140,-104); c.line_to(-128,-92); c.line_to(-172,-40); c.close_path(); c.set_source_rgb(*hx('ffd34d')); c.fill()
    rr(c,-80,-62,160,132,24); grad(c,-80,0,80,0,[(0,hx('5cc6d6')),(1,hx('2b8ba3'))]); c.fill()
    ell(c,0,-62,66,13); c.set_source_rgb(*hx('1f6f85')); c.fill(); c.restore()
    if pour>0:
        ox,oy=x-165*math.cos(tilt)-72*math.sin(-tilt),y-72+165*math.sin(-tilt)
        for i in range(34):
            u=((t*1.9+i*.618)%1); sp=(i%7)/6
            px=ox-(30+250*sp)*u; py=oy+20*u+190*u*u
            c.set_source_rgba(.25,.66,.93,.85*pour*(1-u**6)); ell(c,px,py,5,10,.4*(1-u)); c.fill()
def butterfly(c,x,y,s,col,t,ph):
    f=abs(math.sin(t*9+ph))*.8+.2
    c.save(); c.translate(x,y); c.rotate(.25*math.sin(t*1.3+ph)); c.scale(s,s)
    for q in(-1,1):
        ell(c,q*15*f,-9,16*f,17,q*.4); c.set_source_rgb(*col); c.fill(); ell(c,q*12*f,11,11*f,12); c.set_source_rgb(*mix(col,(1,1,1),.35)); c.fill()
    ell(c,0,0,3.5,16); c.set_source_rgb(*INK); c.fill(); c.restore()
TX=[(["Só *3 metas*","pra 2027?"],130),(["Esse vaso tem","*planta demais.*"],98),(["Falta *espaço,*","e nada cresce","direito."],98),
(["Com metas","*demais,* acontece","igual."],90),(["Fique com *três*","e cuide bem","delas."],98),(["As outras","podem esperar","*no jardim.*"],98),
(["Uma meta","pra cuidar","de *você.*"],100),(["Uma pra","cuidar de","*alguém.*"],100),(["E uma só porque","te faz *feliz.*"],98),
(["Quando tem","espaço, a vida","*floresce.*"],98),(["Qual vai ser a","sua *primeira?*"],100)]
def text(c,t):
    for n,(ls,sz) in enumerate(TX):
        a=A[n]-.12 if n else 0; b=A[n+1]-.12 if n+1<len(TX) else 99
        if t<a or t>=b: continue
        c.select_font_face("Poppins",C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD); c.set_font_size(sz)
        out=1-sm(b-.16,b,t); y=(520 if n==0 else 545)-(len(ls)-1)*sz*.6+sz*.35; k=0; dr=[]
        for l in ls:
            hot=False; ws=[]
            for w in l.split(' '):
                h=hot or w.startswith('*'); hot=h and not w.endswith('*'); ws.append((w.strip('*'),h))
            sp=sz*.27; adv=[c.text_extents(w)[4] for w,_ in ws]; tot=sum(adv)+sp*(len(ws)-1); x=512-tot/2
            assert x>=70 and x+tot<=945,(l,x,x+tot)
            for (w,h),ad in zip(ws,adv):
                p=1 if n==0 else sm(0,.3,t-a-k*.07); k+=1; dr.append((x,y+(1-p)*24,w,h,p*out)); x+=ad+sp
            y+=sz*1.18
        c.set_line_join(C.LINE_JOIN_ROUND)
        for x,y,w,h,al in dr:
            for o,q in((17,.20),(9,1)):
                c.new_path(); c.move_to(x,y); c.text_path(w); c.set_source_rgba(*CREAM,q*al); c.set_line_width(o*2); c.stroke()
        for x,y,w,h,al in dr: c.new_path(); c.move_to(x,y); c.set_source_rgba(*(HOT if h else INK),al); c.show_text(w)
def frame(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(s); v=sm(TW,TF+1.5,t); fl=sm(TF,TF+2.5,t)
    grad(c,0,0,0,1200,[(0,mix(hx('f3cf7a'),hx('6fcbe8'),v)),(.6,mix(hx('fbe6ad'),hx('bfeaf0'),v)),(1,mix(hx('fff3cf'),hx('fff6d2'),v))]); c.paint()
    z=1.13-.13*sm(0,TJ,t)+.05*sm(TF,D,t); c.save(); c.translate(CX,1330); c.scale(z,z); c.translate(-CX,-1330)
    sx,sy=880,215-20*v
    glow(c,sx,sy,430,hx('fff2a0'),.85)
    c.save(); c.translate(sx,sy); c.rotate(t*.12)
    for i in range(12):
        c.rotate(math.pi/6); c.new_path(); c.move_to(88,-13); c.line_to(128+9*math.sin(t*2+i),0); c.line_to(88,13); c.close_path(); c.set_source_rgba(*hx('ffc02e'),.9); c.fill()
    c.restore(); c.new_path(); c.arc(sx,sy,74,0,7); c.set_source_rgb(*hx('ffcf3f')); c.fill()
    for i,(y,sp,q) in enumerate([(235,13,.95),(860,-10,.7),(330,8,.6)]): cloud(c,(i*470+170+sp*t)%(W+500)-250,y,q,.62+.2*v)
    dry=lambda a,b: mix(hx(a),hx(b),v)
    # morros, casinha, arvores
    for (yb,am,fr,ph,a,b) in((1040,46,250,1,'cfc27a','8fd0a0'),(1115,38,180,2.6,'c0b35e','66bd77')):
        c.new_path(); c.move_to(-200,2100)
        for x in range(-200,1301,25): c.line_to(x,yb+am*math.sin(x/fr+ph))
        c.line_to(1300,2100); c.close_path(); c.set_source_rgb(*dry(a,b)); c.fill()
    for x,y,r in((60,1035,62),(150,1055,48),(955,1040,66),(1045,1058,52)):
        c.set_source_rgb(*hx('8a5a34')); c.rectangle(x-7,y,14,120); c.fill()
        w=4*math.sin(t*1.2+x)
        for dx,dy,k in((0,-10,1),(-r*.5,14,.7),(r*.5,14,.7)): c.new_path(); c.arc(x+dx+w,y+dy,r*k,0,7); c.set_source_rgb(*mix(dry('a8a048','3f9f5c'),(1,1,.5),.06*(1-k)*4)); c.fill()
    # cerca
    for x in range(-150,1250,62):
        c.new_path(); c.move_to(x,1235); c.line_to(x,1128); c.line_to(x+17,1108); c.line_to(x+34,1128); c.line_to(x+34,1235); c.close_path(); c.set_source_rgb(*hx('fffaf0')); c.fill()
    c.set_source_rgb(*hx('ece2cd')); c.rectangle(-200,1150,1500,15); c.fill(); c.rectangle(-200,1198,1500,15); c.fill()
    # chao, canteiro, grama
    grad(c,0,1215,0,1900,[(0,dry('c9bb62','6cc25f')),(1,dry('9c9444','2f8a4a'))]); c.rectangle(-200,1215,1500,1200); c.fill()
    for x0,x1 in((-150,318),(722,1240)):
        rr(c,x0,1236,x1-x0,92,42); grad(c,0,1236,0,1330,[(0,hx('8a5a38')),(1,hx('6a4027'))]); c.fill()
        for j in range(4): c.set_source_rgba(*hx('4f2e1b'),.45); ell(c,x0+60+j*(x1-x0-110)/3,1262+(j%2)*36,26,5); c.fill()
    q=random.Random(9)
    for i in range(95):
        x=q.random()*1300-110; y=1350+q.random()**.8*620; s2=.7+(y-1350)/500; w=.18*math.sin(t*1.7+x*.01)
        c.set_source_rgb(*mix(dry('b3a94e','4fae55'),(.1,.35,.15),.5*q.random()))
        for d in(-.4,0,.4): c.new_path(); c.move_to(x-5*s2,y); c.line_to(x+26*s2*math.sin(d+w),y-34*s2*math.cos(d)); c.line_to(x+5*s2,y); c.close_path(); c.fill()
        if i%4==0:
            o=back(TF+.2+q.random()*1.8,TF+1+q.random()*1.8,t) if t>TF else 0
            if not(260<x<790 and y<1560): flower(c,x,y-22,20*s2,i//4%3,max(0,o),t)
    # mudas que ja foram plantadas
    def outp(o):
        u=(t-o['t0'])/.8; wob=.0
        if u<=0: return plant(c,CX+o['dx'],RIM+10,o['L'],o['ln'],.95,.12,o['k'],t,o['dx'],1.05)
        tx,ty=o['to']
        if u<1:
            x=CX+o['dx']+(tx-CX-o['dx'])*u; y=RIM+(ty-RIM)*u-330*4*u*(1-u)*.5
            c.save(); c.translate(x,y); c.rotate((1 if o['ln']>0 else -1)*2*math.pi*sm(0,1,u))
            c.set_source_rgb(*hx('6a4027')); ell(c,0,4,20,14); c.fill()
            plant(c,0,0,o['L']*(1-.25*u),o['ln']*(1-u),.9*(1-u),.12+.3*u,o['k'],t,o['dx']); c.restore(); return
        k=t-o['t0']-.8; he=.42+.58*sm(0,5,k); b=.22*math.exp(-k*4)*math.sin(k*16)
        L=o['L']*.75*(1+.0*k)+25*sm(TF-1,TF+1.5,t)
        tip=plant(c,tx,ty,L*(1+b),.14*math.sin(tx),.35*(1-he),he,o['k'],t,o['dx'],.85)
        ell(c,tx,ty+3,30,11); c.set_source_rgb(*hx('7a4c2e')); c.fill()
        if k<.5:
            for j in range(7): a=math.pi*(j+.5)/7; c.set_source_rgba(*hx('8a5a38'),1-k*2); ell(c,tx+95*k*2*math.cos(a)*.6,ty-80*k*2*math.sin(a)*.8+120*k*k,6,6); c.fill()
        flower(c,*tip,33,o['k'],max(0,back(TF+.1*(o['dx']%7),TF+.9+.1*(o['dx']%7),t)) if t>TF else 0,t)
    for o in sorted(OUT,key=lambda o:o['to'][1]):
        if t>=o['t0']+.8: outp(o)
    # terra e mudas no vaso
    ell(c,CX,RIM+2,214,24); c.set_source_rgb(*hx('5a341f')); c.fill()
    for o in OUT:
        if t<o['t0']: outp(o)
    gr=sm(TW+.2,A[8],t); he=.15+.85*sm(TW,TW+2.2,t)
    for i,(dx,ln,k) in enumerate(KEEP):
        dr=.8*(1-sm(TJ+1.2,TW+1.8,t)); L=170+(45 if i==1 else 15)*gr
        b=back(TB[i],TB[i]+.7,t) if t>TB[i] else 0
        tip=plant(c,CX+dx,RIM+10,L+12*max(0,b),ln,dr,he,k,t,i*2,1.1)
        if t>TB[i]:
            glow(c,*tip,190,hx('fff0a8'),.75*math.exp(-((t-TB[i]-.3)/.5)**2)+.18)
            if i==1:   # cuidar de alguem: duas flores juntas
                flower(c,tip[0]-30,tip[1]+6,56,k,b,t); flower(c,tip[0]+36,tip[1]-22,44,k,max(0,back(TB[i]+.25,TB[i]+.95,t)) if t>TB[i]+.25 else 0,t)
            else: flower(c,*tip,74,k,b,t)
            for j in range(12):
                u=(t-TB[i]-.1)/1.1
                if 0<u<1: a=j*math.pi/6+i; d=60+120*u; c.set_source_rgba(*PET[k][0],(1-u)); ell(c,tip[0]+d*math.cos(a),tip[1]+d*math.sin(a)+50*u*u,8*(1-u*.4),5,a); c.fill()
        elif he>.6: ell(c,tip[0],tip[1]-6,15*he,20*he); c.set_source_rgb(*mix(hx('6fbf4a'),PET[k][0],sm(TB[i]-1.2,TB[i],t))); c.fill()
    hap=.35*sm(TJ+1,TW,t)+.35*sm(TB[0]-.3,TB[0]+.4,t)+.3*sm(TB[2]-.2,TB[2]+.4,t); pot(c,t,hap)
    for o in OUT:
        if o['t0']<=t<o['t0']+.8: outp(o)
    can(c,t)
    for i,(col,x,y) in enumerate((('ff7eb0',250,985),('ffb52e',800,1010),('8a6cf0',905,1130))):
        e=sm(TB[i],TB[i]+2.2,t)
        if e>0: d=(1-e)*600*(-1 if i==0 else 1); butterfly(c,x+d+60*math.sin(t*.9+i*2),y-(1-e)*160+38*math.sin(t*1.5+i),1.35,hx(col),t,i*2)
    # petalas no ar
    q=random.Random(3)
    for i in range(26):
        x0,y0,sp,k=q.random()*1200-60,q.random()*2000,60+q.random()*70,i%3
        y=(y0+sp*t)%2000-40; x=x0+45*math.sin(t*1.1+i)
        c.set_source_rgba(*PET[k][0],.75*fl*(1 if not 330<y<760 else .35)); ell(c,x,y,11,6,t*1.4+i); c.fill()
    c.restore(); text(c,t)
    s.flush(); a=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4); return cv2.cvtColor(a,cv2.COLOR_BGRA2RGB)
if __name__=='__main__':
    if sys.argv[2]=='s':
        o=[cv2.resize(cv2.cvtColor(frame(float(x)),cv2.COLOR_RGB2BGR),(486,864),interpolation=cv2.INTER_AREA) for x in sys.argv[4:]]
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)]))
    else:
        out,a,b=sys.argv[3],int(sys.argv[4]),min(int(sys.argv[5]),round(D*F))
        p=subprocess.Popen(['ffmpeg']+f'-v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 20 -preset veryfast -threads 1 -pix_fmt yuv420p'.split()+[out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/F).tobytes())
        p.stdin.close(); sys.exit(p.wait())
