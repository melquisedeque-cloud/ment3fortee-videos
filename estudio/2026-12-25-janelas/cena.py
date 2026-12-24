import cairocffi as C, numpy as np, cv2, math, sys, subprocess, random
W,H,F,D=1080,1920,30,29.0
def cl(x): return min(1,max(0,x))
def sm(a,b,x):
    x=cl((x-a)/(b-a)); return x*x*(3-2*x)
def mix(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))
def hx(h): return tuple(int(h[i:i+2],16)/255 for i in(0,2,4))
GOLD=hx('ffc861'); WARM=hx('ffb84d')
R=random.Random(12)
stars=[(R.random()*W,R.random()*1050,R.random()*1.7+.5,R.random()*6) for _ in range(150)]
# ---- cidade: fileiras de casas do fundo para a frente
PAL=['c8664f','3f8f8a','d9a441','7a5a8c','4a7fa0','c98a6b','5f8f5a','b5506a']
HOUSES=[]
for row,(yb,w,am) in enumerate([(1060,78,105),(1130,92,95),(1215,112,80),(1320,134,55),(1440,160,25)]):
    x=-150+R.random()*40
    while x<W+160:
        ww=w*(.85+.4*R.random()); hh=w*(1.0+.75*R.random())
        y=yb-am*math.exp(-((x-770)/330)**2)-20*math.sin(x/170+row)
        HOUSES.append(dict(row=row,x=x,y=y,w=ww,h=hh,col=hx(R.choice(PAL)),roof=R.random()<.55,tank=R.random()<.45,win=[],s=R.random()))
        x+=ww*(.94+.05*R.random())
REC=(800,1215)       # janela de quem recebe
ME=(300,1335)        # janela de quem manda
T1,T2=12.3,14.1      # voo da 1a mensagem
T3,T4=22.4,24.2      # a resposta volta
for h in HOUSES:
    n=1 if h['w']<88 else 2; ws=h['w']*(.30 if n==1 else .24); floors=2 if h['h']>h['w']*1.2 else 1
    for fl in range(floors):
        for i in range(n):
            wx=h['x']+h['w']*((i+.5)/n if n==1 else (.27+.46*i)); wy=h['y']-h['h']+h['w']*(.36+.62*fl)
            d=math.hypot(wx-REC[0],wy-REC[1])
            h['win'].append((wx,wy,ws,ws*1.25,15.6+5.2*(cl(d/800))**.75+R.random()*1.1,R.random()))
def bez(a,b,lift,u):
    m=((a[0]+b[0])/2,min(a[1],b[1])-lift); v=1-u
    return tuple(v*v*p+2*u*v*q+u*u*r for p,q,r in zip(a,m,b))
# faiscas da corrente
allw=[w for h in HOUSES if h['row']<4 for w in h['win'] if 40<w[0]<1040]
R2=random.Random(5); SPK=[]
for w in R2.sample(allw,34):
    src=REC if w[4]<17.6 else R2.choice([v for v in allw if v[4]<w[4]-1.2] or [REC])
    SPK.append((src[:2],w[:2],w[4]-1.1,w[4],40+R2.random()*110))
def glow(c,x,y,r,col,a):
    if a<.004: return
    g=C.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,*col,a); g.add_color_stop_rgba(.3,*col,a*.42); g.add_color_stop_rgba(.65,*col,a*.1); g.add_color_stop_rgba(1,*col,0)
    c.save(); c.set_operator(C.OPERATOR_ADD); c.set_source(g); c.rectangle(x-r,y-r,2*r,2*r); c.fill(); c.restore()
def rr(c,x,y,w,h,r):
    c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def heart(c,x,y,s):
    c.new_path(); c.move_to(x,y+s*.8); c.curve_to(x-s*1.5,y-s*.2,x-s*.7,y-s*1.1,x,y-s*.35); c.curve_to(x+s*.7,y-s*1.1,x+s*1.5,y-s*.2,x,y+s*.8); c.close_path()
def bubble(c,x,y,s,rot):
    if s<.02: return
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    rr(c,-36,-28,72,50,18); c.set_source_rgb(1,.95,.8); c.fill()
    c.move_to(-20,16); c.line_to(-26,38); c.line_to(0,20); c.close_path(); c.fill()
    heart(c,0,-2,15); c.set_source_rgb(*hx('e2524f')); c.fill(); c.restore()
NIGHT=hx('0a2b36')
def house(c,h,t,lit):
    dep=(4-h['row'])/4
    base=mix(mix(NIGHT,h['col'],.20+.05*h['row']),h['col'],.16*lit)
    base=mix(base,hx('17505a'),.38*dep)
    x,y,w,hh=h['x'],h['y'],h['w'],h['h']; top=y-hh
    g=C.LinearGradient(0,top,0,y+60); g.add_color_stop_rgb(0,*base); g.add_color_stop_rgb(1,*mix(base,(.02,.07,.1),.6))
    c.set_source(g); c.rectangle(x,top,w,hh+900); c.fill()
    c.set_source_rgb(*mix(base,(.01,.05,.08),.55))
    if h['roof']:
        c.move_to(x-w*.07,top+2); c.line_to(x+w*.5,top-w*.32); c.line_to(x+w*1.07,top+2); c.close_path(); c.fill()
    else:
        c.rectangle(x-w*.03,top-w*.05,w*1.06,w*.08); c.fill()
        if h['tank']: rr(c,x+w*.55,top-w*.30,w*.3,w*.26,w*.05); c.fill()
def window(c,wx,wy,ww,wh,l,t,p):
    off=hx('0b2f3a'); fl=1-.05*math.sin(t*3+p*20)
    pop=1+.18*math.sin(math.pi*cl(l))*(l<1)
    ww*=pop; wh*=pop
    c.set_source_rgb(*mix(off,WARM,l*fl)); c.rectangle(wx-ww/2,wy-wh/2,ww,wh); c.fill()
    if l>.02:
        c.set_source_rgba(1,.95,.72,.55*l); c.rectangle(wx-ww*.36,wy-wh*.05,ww*.72,wh*.42); c.fill()
    c.set_source_rgba(.03,.12,.16,.8); c.set_line_width(max(1.6,ww*.07)); c.move_to(wx,wy-wh/2); c.line_to(wx,wy+wh/2); c.stroke()
def person(c,x,y,s,l,kind,t,phone,wave):
    """busto flat; l = quanto a sala esta iluminada; phone = brilho do celular"""
    dim=hx('0d3440')
    def k(h,a=.0): return mix(mix(dim,hx(h),.30+.35*phone*a),hx(h),l)
    c.save(); c.translate(x,y); c.scale(s,s); br=1.5*math.sin(t*1.6+x)
    hair,skin,shirt=(k('3a2018'),k('a8683f',1),k('d9503f',1)) if kind==0 else (k('a9a6a8'),k('c98d62',1),k('2f8f86',1))
    bow=(1-l)*9*(kind==0)
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND)
    if kind==0:
        c.set_source_rgb(*hair)
        for i in range(11):
            a=math.pi*(.93+1.14*i/10); c.arc(46*math.cos(a),-52+bow+br+44*math.sin(a),24,0,7); c.fill()
        c.arc(0,-60+bow+br,48,0,7); c.fill()
    c.set_source_rgb(*mix(skin,(.1,.05,.05),.18)); rr(c,-15,-30+br,30,50,10); c.fill()
    c.set_source_rgb(*shirt); c.new_path(); c.move_to(-86,120); c.curve_to(-88,30,-50,14+br,-14,8+br); c.curve_to(-8,24+br,8,24+br,14,8+br); c.curve_to(50,14+br,88,30,86,120); c.close_path(); c.fill()
    c.set_source_rgb(*skin); c.save(); c.translate(0,-54+bow+br); c.scale(1,1.16); c.arc(0,0,34,0,7); c.restore(); c.fill()
    c.set_source_rgb(*hair)
    if kind==0:
        c.new_path(); c.arc(0,-68+bow+br,37,math.pi,0); c.curve_to(20,-80+bow+br,-10,-84+bow+br,-37,-60+bow+br); c.close_path(); c.fill()
    else:
        c.new_path(); c.arc(0,-66+br,37,math.pi*.98,.06); c.curve_to(24,-84+br,-20,-86+br,-37,-60+br); c.close_path(); c.fill(); c.arc(0,-108+br,17,0,7); c.fill()
    # rosto simples
    ink=mix(skin,(.08,.03,.03),.75); c.set_source_rgb(*ink); c.set_line_width(3.2)
    ey=-52+bow*1.4+br
    for q in(-13,13):
        c.new_path(); c.arc(q,ey,5,(math.pi if l>.5 else 0),(0 if l>.5 else math.pi)); c.stroke()
    c.new_path(); sml=9*l+2; c.move_to(-9,ey+20); c.curve_to(-5,ey+20+sml,5,ey+20+sml,9,ey+20); c.stroke()
    # bracos
    c.set_line_width(24)
    if phone>0 or kind==0:
        c.set_source_rgb(*mix(shirt,(0,.05,.08),.2)); c.move_to(-70,70); c.line_to(-52,112); c.line_to(-14,84); c.stroke()
        c.set_source_rgb(*skin); c.set_line_width(20); c.move_to(-16,85); c.line_to(-6,80); c.stroke()
        c.save(); c.translate(2,62); c.rotate(-.12); rr(c,-17,-30,34,58,6); c.set_source_rgb(*mix(hx('0a161c'),hx('26343a'),l)); c.fill()
        rr(c,-13,-25,26,48,3); c.set_source_rgb(*mix(hx('0f2a33'),hx('bfeeff'),.15+.85*phone)); c.fill(); c.restore()
    if wave>0:
        a=.35*math.sin(t*7)*wave; ex,ey2=88,92-32*wave; hx2=ex-6*wave+70*math.sin(a); hy2=ey2-84*wave*math.cos(a)+(1-wave)*18
        c.set_source_rgb(*mix(shirt,(0,.05,.08),.12)); c.set_line_width(24); c.move_to(66,58); c.line_to(ex,ey2); c.stroke()
        c.set_source_rgb(*skin); c.set_line_width(17); c.move_to(ex,ey2); c.line_to(hx2,hy2); c.stroke(); c.arc(hx2,hy2,14,0,7); c.fill()
    elif kind==0:
        c.set_source_rgb(*mix(shirt,(0,.05,.08),.12)); c.set_line_width(24); c.move_to(70,70); c.line_to(54,112); c.line_to(26,92); c.stroke()
        tap=3*abs(math.sin(t*9))*(8<t<12.2)
        c.set_source_rgb(*skin); c.set_line_width(18); c.move_to(26,90); c.line_to(18,76-tap); c.stroke()
    c.restore()
def bigwin(c,x,y,w,h,l,t,kind,phone,wave,ps):
    c.set_source_rgb(*mix(hx('123c46'),hx('f3e3c4'),.25+.6*l)); c.rectangle(x-w/2-13,y-h/2-13,w+26,h+26); c.fill()
    g=C.LinearGradient(0,y-h/2,0,y+h/2); g.add_color_stop_rgb(0,*mix(hx('08242e'),hx('f0a040'),l)); g.add_color_stop_rgb(1,*mix(hx('0c3440'),hx('ffd98a'),l))
    c.set_source(g); c.rectangle(x-w/2,y-h/2,w,h); c.fill()
    c.save(); c.rectangle(x-w/2,y-h/2,w,h); c.clip()
    # quadro na parede e cortinas
    c.set_source_rgba(*mix(hx('0d3a46'),hx('c9713a'),l),.8); c.rectangle(x-w*.40,y-h*.36,w*.2,h*.17); c.fill()
    if phone>0: glow(c,x,y+h*.24,w*.75,hx('58c8e8'),.42*phone)
    person(c,x,y+h/2-112*ps,ps,l,kind,t,phone,wave)
    if phone>0: glow(c,x,y+h*.2,w*.42,hx('6fd8f5'),.30*phone)
    cur=mix(hx('0f4450'),hx('d8693f'),l)
    for sg in(-1,1):
        c.new_path(); e=x+sg*w/2; sw=4*math.sin(t*1.1+sg); c.move_to(e,y-h/2); c.line_to(e-sg*w*.20,y-h/2); c.curve_to(e-sg*w*.17,y-h*.1,e-sg*(w*.05+sw),y+h*.1,e-sg*(w*.09+sw),y+h/2); c.line_to(e,y+h/2); c.close_path(); c.set_source_rgb(*cur); c.fill()
    c.restore()
    c.set_source_rgb(*mix(hx('17505a'),hx('f7e8cc'),.2+.6*l)); c.rectangle(x-w/2-24,y+h/2+8,w+48,16); c.fill()
def front(c,x,top,w,col,lit):
    b=mix(mix(NIGHT,col,.34),col,.22*lit)
    g=C.LinearGradient(0,top,0,top+700); g.add_color_stop_rgb(0,*b); g.add_color_stop_rgb(1,*mix(b,(.01,.05,.07),.75)); c.set_source(g); c.rectangle(x,top,w,1200); c.fill()
    c.set_source_rgb(*mix(b,(.01,.05,.08),.5)); c.rectangle(x-14,top-16,w+28,26); c.fill()
BC=['ffcf5c','ff6b57','5fd6c0','ffcf5c','ff9ecb','7fc4ff']
def bulbs(c,a,b,sag,n,t,t0,step):
    P=lambda u:(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u+sag*4*u*(1-u)+3*math.sin(t*1.3+u*5))
    c.set_source_rgb(.02,.09,.12); c.set_line_width(3); c.move_to(*P(0))
    for i in range(1,25): c.line_to(*P(i/24))
    c.stroke()
    for i in range(n):
        x,y=P((i+.5)/n); l=sm(0,.35,t-t0-i*step)*(.82+.18*math.sin(t*4+i*1.9)); col=hx(BC[i%6])
        c.set_source_rgb(*mix(hx('16424c'),col,l)); c.save(); c.translate(x,y+11); c.scale(1,1.3); c.arc(0,0,8,0,7); c.restore(); c.fill()
        glow(c,x,y+11,48,col,.5*l)
def cat(c,x,y,t):
    c.set_source_rgb(.015,.07,.095); c.save(); c.translate(x,y)
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(8); w=math.sin(t*1.8); c.move_to(20,-6); c.curve_to(52,-2,46+8*w,-34,60+16*w,-50); c.stroke()
    c.new_path(); c.move_to(-20,0); c.curve_to(-24,-36,-14,-52,-2,-54); c.curve_to(20,-44,28,-20,24,0); c.close_path(); c.fill()
    c.arc(-8,-62,17,0,7); c.fill()
    for q in(-1,1): c.move_to(-8+q*4,-74); c.line_to(-8+q*14,-90); c.line_to(-8+q*17,-66); c.close_path(); c.fill()
    c.restore()
TX=[(0,3.8,["Não é tarde","demais.","É *Natal.*"],100),
(4,7.8,["Tem uma","*mensagem de Natal*","esperando você."],80),
(8,11.8,["Não precisa","ser bonita","nem *longa.*"],96),
(12,15.8,["“Lembrei de você”","já *acende*","uma janela."],88),
(16,19.8,["E quem recebe *luz*","sempre acha pra","quem passar."],80),
(20,23.8,["Começa por","quem te faz","*bem.*"],98),
(24,99,["Pra quem","você vai mandar","a *sua?*"],94)]
def text(c,t):
    for n,(a,b,ls,sz) in enumerate(TX):
        if t<a or t>b+.2: continue
        c.select_font_face("Poppins",C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD); c.set_font_size(sz)
        out=1-sm(b-.15,b+.2,t); y=570-(len(ls)-1)*sz*.62; k=0
        for l in ls:
            hot=False; ws=[]
            for w in l.split(' '):
                h=hot or w.startswith('*'); hot=h and not w.endswith('*'); ws.append((w.strip('*'),h))
            sp=sz*.27; adv=[c.text_extents(w)[4] for w,_ in ws]; tot=sum(adv)+sp*(len(ws)-1); x=520-tot/2
            assert x>=70 and x+tot<=945,(l,x,x+tot)
            for (w,h),ad in zip(ws,adv):
                p=1 if n==0 else sm(0,.4,t-a-k*.1); k+=1
                al=p*out; yy=y+(1-p)*26
                for o,q in((9,.10),(6,.14),(3,.22)):
                    c.move_to(x,yy+3); c.text_path(w); c.set_source_rgba(.01,.07,.1,q*al); c.set_line_width(o*2); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
                c.move_to(x,yy); c.set_source_rgba(*(GOLD if h else (1,1,1)),al); c.show_text(w); x+=ad+sp
            y+=sz*1.24
def frame(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(s); lit=sm(15.5,22,t)
    g=C.LinearGradient(0,0,0,1250)
    for o,a,b in((0,'03141d','07222c'),(.5,'07303b','0f4550'),(1,'145660','b0683f')): g.add_color_stop_rgb(o,*mix(hx(a),hx(b),lit*(.75 if o==1 else 1)))
    c.set_source(g); c.paint()
    for x,y,r,p in stars:
        c.set_source_rgba(1,1,.94,(.5+.45*math.sin(t*1.9+p))*(1-y/1250)); c.arc((x+t*2.2)%W,y,r,0,7); c.fill()
    # lua
    glow(c,850,215,330,hx('bfe8e0'),.30); c.set_source_rgb(.93,.97,.9); c.arc(850,215,50,0,7); c.fill()
    c.set_source_rgba(.75,.85,.8,.6)
    for q in((835,200,10),(866,230,7),(852,186,5)): c.arc(*q,0,7); c.fill()
    # nuvens finas
    for i,(y,sp,w) in enumerate([(265,9,300),(800,14,380),(905,-8,460)]):
        x=(i*430+200+sp*t)%(W+800)-400
        c.save(); c.translate(x,y); c.scale(1,.09); q=C.RadialGradient(0,0,0,0,0,w); q.add_color_stop_rgba(0,.7,.9,.9,.16); q.add_color_stop_rgba(1,.7,.9,.9,0); c.set_source(q); c.arc(0,0,w,0,7); c.fill(); c.restore()
    z=1.24-.24*sm(0,15,t)+.035*sm(17,29,t)
    fx,fy=mix(ME,(540,1200),sm(17,29,t)) if t>17 else ME
    c.save(); c.translate(fx,fy); c.scale(z,z); c.translate(-fx,-fy)
    glow(c,700,1080,760,hx('ff9a4a'),.34*lit)
    for r in range(5):
        for h in HOUSES:
            if h['row']!=r: continue
            house(c,h,t,lit)
        for h in HOUSES:
            if h['row']!=r: continue
            for w in h['win']:
                l=sm(w[4]-.05,w[4]+.35,t); window(c,*w[:4],l,t,w[5]); glow(c,w[0],w[1],w[2]*2.6,WARM,.30*l)
    lr=sm(T2-.05,T2+.6,t); lm=sm(T4-.05,T4+.8,t)
    # casa de quem recebe
    front(c,655,1080,300,hx('4a9a94'),max(.6*lr,lit))
    bigwin(c,REC[0],REC[1],150,175,lr,t,1,0,sm(14.9,15.5,t)*(1-sm(17.5,18.2,t))+sm(24.6,25.2,t),.68)
    glow(c,REC[0],REC[1],330,WARM,.45*lr+.4*math.exp(-((t-T2-.15)/.25)**2))
    # casa de quem manda
    front(c,-300,1130,850,hx('d06a4c'),max(.9*lm,.6*lit))
    ph=(.75+.12*math.sin(t*2.3)+.25*sm(7.8,8.4,t))*(1-.75*sm(T1,T1+.8,t))+.6*math.exp(-((t-T4)/.35)**2)
    bigwin(c,ME[0],ME[1],290,290,lm,t,0,cl(ph),sm(25,25.7,t),1.08)
    glow(c,ME[0],ME[1],480,WARM,.42*lm+.4*math.exp(-((t-T4-.15)/.25)**2))
    cat(c,455,1116,t)
    bulbs(c,(-120,1150),(548,1140),42,13,t,19.6,.09)
    bulbs(c,(560,1140),(655,1100),20,3,t,18.9,.1)
    bulbs(c,(655,1100),(955,1100),24,7,t,16.3,.12)
    # muro e folhagem na base
    q=C.LinearGradient(0,1540,0,1960); q.add_color_stop_rgba(0,.01,.07,.09,0); q.add_color_stop_rgba(.55,.01,.06,.08,.85); q.add_color_stop_rgba(1,.01,.05,.07,1); c.set_source(q); c.rectangle(-300,1540,1700,900); c.fill()
    for i in range(26):
        r=random.Random(i+70); x=-60+i*48; b=1960; c.set_source_rgb(*mix((.012,.075,.09),(.05,.13,.10),lit*r.random()))
        for j in range(5):
            a=(j-2)*.34+.06*math.sin(t*1.2+i+j); L=190+130*r.random(); ex,ey=x+L*math.sin(a),b-L*math.cos(a)
            c.new_path(); c.move_to(x,b); c.curve_to(x-24,b-L*.5,ex-20,ey+50,ex,ey); c.curve_to(ex+18,ey+60,x+28,b-L*.4,x,b); c.fill()
    # mensagens voando
    def fly(a,b,t0,t1,lift,big):
        if not t0<=t<=t1+.45: return
        u=(t-t0)/(t1-t0); e=lambda v:sm(0,1,v)
        for i in range(26 if big else 12):
            v=u-i*(.016 if big else .03)
            if 0<v<1:
                x,y=bez(a,b,lift,e(v)); fa=(1-i/(26 if big else 12)); jx=6*math.sin(i*2.3+t*5) if big else 0
                glow(c,x+jx,y+jx*.6,(40 if big else 17)*fa+4,GOLD,.55*fa)
        if u<1:
            x,y=bez(a,b,lift,e(u))
            if big:
                glow(c,x,y,150,GOLD,.6); bubble(c,x,y,.95*sm(0,.12,u)*(1-.45*sm(.85,1,u)),.14*math.sin(t*5))
            else: c.set_source_rgb(1,.96,.8); c.arc(x,y,4.5,0,7); c.fill()
    for a,b,t0,t1,l in SPK: fly(a,b,t0,t1,l,False)
    fly((ME[0]+10,ME[1]+40),REC,T1,T2,210,True)
    fly(REC,(ME[0]+10,ME[1]+10),T3,T4,210,True)
    c.restore()
    text(c,t)
    s.flush(); a=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4); a=cv2.cvtColor(a,cv2.COLOR_BGRA2RGB)
    return cv2.add(a.astype(np.int16),NZ[int(t*F)%6]).clip(0,255).astype(np.uint8)
NZ=[np.repeat(np.random.RandomState(i).randint(-3,4,(H,W,1)),3,2).astype(np.int16) for i in range(6)]
if __name__=='__main__':
    if sys.argv[1]=='s':
        o=[cv2.resize(cv2.cvtColor(frame(float(x)),cv2.COLOR_RGB2BGR),(486,864),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[:4]),np.hstack(o[4:8])]))
    else:
        out,a,b=sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
        p=subprocess.Popen(['ffmpeg']+f'-v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 20 -preset veryfast -threads 1 -pix_fmt yuv420p'.split()+[out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/F).tobytes())
        p.stdin.close(); sys.exit(p.wait())
