# Barquinho com medo de 7 ondas: abre a vela, sobe uma de cada vez e ve o ano novo nascer.
# uso: cena.py TEMPOS.json s FOLHA.png t1 t2 ... | cena.py TEMPOS.json v SAIDA.mp4 quadro_ini quadro_fim
import cairocffi as C, numpy as np, cv2, math, sys, subprocess, random, json
from scipy.interpolate import PchipInterpolator
W,H,F=1080,1920,30
TP=json.load(open(sys.argv[1],encoding='utf-8')); A=[x['inicio'] for x in TP]
D=math.ceil((TP[-1]['fim']+3.3)*F)/F
def cl(x): return min(1,max(0,x))
def sm(a,b,x):
    x=cl((x-a)/(b-a)); return x*x*(3-2*x)
def back(a,b,x):
    x=cl((x-a)/(b-a))-1; return 1+x*x*(2.7*x+1.7)
def mix(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))
def hx(h): return tuple(int(h[i:i+2],16)/255 for i in(0,2,4))
INK=hx('0f2f4a'); HOT=hx('e0264a'); CREAM=hx('fffdf2')
XW=[0,800,1600,2560,3330,4100,4880]; HW=[270,290,300,250,260,270,350]
TC=[A[1]+1.1,A[2]+2.15,A[3]+1.5,A[5]+.45,A[5]+1.75,A[5]+2.9,A[6]+1.0]   # hora de cada crista
TS=A[4]+.15; TN=TC[6]-.3; TM=A[7]+1.25                                    # vela, sol, medo encolhe
K=[(0,-500),(A[1],-430),(TC[0],0),(TC[0]+.9,300),(A[2]+.1,470),(A[2]+1.15,390),(TC[1],800),(TC[1]+.7,1130),(TC[2],1600),(TC[2]+.9,1880),(A[4],1970),(A[4]+1.3,2130),
   (TC[3],2560),(TC[4],3330),(TC[5],4100),(TC[6],4860),(A[7]-.5,4925),(A[7]+1.3,5480),(D+1,6250)]
BX=PchipInterpolator(*zip(*K)); SX=PchipInterpolator([0,A[1],A[2],A[6],D+1],[285,320,430,430,400])
def grad(c,x0,y0,x1,y1,st):
    g=C.LinearGradient(x0,y0,x1,y1)
    for o,col in st: g.add_color_stop_rgba(o,*(col if len(col)==4 else (*col,1)))
    c.set_source(g)
def glow(c,x,y,r,col,a):
    g=C.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,*col,a); g.add_color_stop_rgba(.45,*col,a*.4); g.add_color_stop_rgba(1,*col,0)
    c.set_source(g); c.rectangle(x-r,y-r,2*r,2*r); c.fill()
def ell(c,x,y,a,b,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(a,max(b,.01)); c.new_path(); c.arc(0,0,1,0,7); c.restore()
def cloud(c,x,y,s,col,a):
    c.push_group(); c.set_source_rgb(*col)
    for dx,dy,r in((-90,10,48),(-35,-18,66),(38,-10,58),(95,14,42)): c.new_path(); c.arc(x+dx*s,y+dy*s,r*s,0,7); c.fill()
    c.rectangle(x-90*s,y+8*s,185*s,48*s); c.fill(); c.pop_group_to_source(); c.paint_with_alpha(a)
def sea(X,t):
    X=np.asarray(X,float); h=11*np.sin(X/95+t*2.1)+8*np.sin(X/61-t*1.6)+16*sm(A[7],A[7]+1,t)*np.sin(X/210+t*1.4)
    for x,a in zip(XW,HW):
        d=X-x; h=h+a*np.exp(-(d/np.where(d<0,140,205))**2)
    return h
def boat(c,t,hap,op):
    # mastro e vela
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND)
    c.set_source_rgb(*hx('7a4526')); c.set_line_width(17); c.move_to(-8,-70); c.line_to(-8,-385); c.stroke()
    fl=14*math.sin(t*9)
    c.new_path(); c.move_to(-8,-385); c.curve_to(30,-402+fl,55,-372-fl,88,-378+fl*.6); c.line_to(-8,-338); c.close_path(); c.set_source_rgb(*hx('ff5d73')); c.fill()
    top=-128-215*op; b=(1+.10*math.sin(t*3.1))*op
    if op>.03:
        def sail(): c.new_path(); c.move_to(4,top); c.curve_to(60+90*b,top+50,150+50*b,-205,172,-126); c.line_to(4,-126); c.close_path()
        c.save(); sail(); c.clip(); c.set_source_rgb(*hx('ffd23f')); c.paint()
        c.set_source_rgb(*hx('fffaf0'))
        for i in range(4): y=-126-i*68; c.rectangle(-10,y-34,300,34); c.fill()
        c.set_source_rgba(.8,.35,.1,.13); c.rectangle(0,-360,30,240); c.fill(); c.restore()
    if op<.97:  # vela enrolada
        c.set_source_rgb(*hx('f4dfa0')); c.set_line_width(34*(1-op)+4); c.move_to(20,-138); c.line_to(150,-138); c.stroke()
        c.set_source_rgba(*hx('a7792e'),1-op); c.set_line_width(6)
        for x in(45,85,125): c.move_to(x,-155); c.line_to(x-8,-121); c.stroke()
    c.set_source_rgb(*hx('7a4526')); c.set_line_width(12); c.move_to(-8,-122); c.line_to(178,-122); c.stroke()
    # casco
    def hull(): c.new_path(); c.move_to(-182,-88); c.curve_to(-90,-66,80,-66,205,-112); c.curve_to(190,-20,140,62,80,66); c.line_to(-100,66); c.curve_to(-150,60,-176,-10,-182,-88); c.close_path()
    c.save(); hull(); c.clip(); grad(c,0,-110,0,66,[(0,hx('f4503f')),(1,hx('c42a44'))]); c.paint()
    c.set_source_rgb(*hx('fff6e4')); c.rectangle(-220,36,460,60); c.fill(); c.restore()
    c.set_source_rgb(*hx('ffd9a0')); c.set_line_width(16); c.new_path(); c.move_to(-184,-88); c.curve_to(-90,-66,80,-66,206,-112); c.stroke()
    # rosto
    ink=hx('3a0f1c'); bl=1 if (t%3.4)>.13 or t<1 else .1
    for q in(-1,1):
        x=52+q*48; ell(c,x,-30,29,33*bl); c.set_source_rgb(1,1,1); c.fill()
        if bl>.5: ell(c,x+9,-36+8*hap,17,21); c.set_source_rgb(*ink); c.fill(); ell(c,x+15,-44+8*hap,6,7); c.set_source_rgb(1,1,1); c.fill()
        ell(c,52+q*92,2,17,11); c.set_source_rgba(1,.72,.62,.75); c.fill()
        i,o=-72+2*hap,-60-14*hap; c.set_source_rgb(*ink); c.set_line_width(8); c.new_path(); c.move_to(x-q*20,i); c.curve_to(x-q*5,i-5+3*hap,x+q*8,o-4,x+q*24,o); c.stroke()
    c.set_source_rgb(*ink)
    if hap>.5: k=(hap-.5)*2; c.new_path(); c.move_to(24,8); c.curve_to(32,8+40*k,72,8+40*k,80,8); c.close_path(); c.fill()
    else: ell(c,52,20,13,11*(1-hap*1.3)+2*math.sin(t*14)*(1-hap)); c.fill()
def fear(c,t,s,calm):
    c.save(); c.scale(s,s); c.translate(4*math.sin(t*17)*(1-calm),6*math.sin(t*2.6))
    c.set_source_rgb(*hx('6a5aa8'))
    for dx,dy,r in((-52,6,38),(-20,-26,48),(28,-20,46),(56,8,34),(0,14,48)): c.new_path(); c.arc(dx+3*math.sin(t*3+dx),dy,r,0,7); c.fill()
    for q in(-1,1):
        ell(c,q*25+4,-12,17,20 if (t%2.7)>.12 or t<1 else 2); c.set_source_rgb(1,1,1); c.fill(); ell(c,q*25+8,-10,8,10); c.set_source_rgb(*INK); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(6); c.new_path()
    if calm>.6: c.move_to(-10,18); c.curve_to(-4,27,10,27,16,18)
    else: c.move_to(-14,25); c.curve_to(-6,14,0,30,6,19); c.curve_to(10,14,16,18,20,25)
    c.stroke(); c.restore()
TX=[(["Ele tinha medo","de *7 ondas.*"],112),(["A primeira","quase *virou*","o barquinho."],98),(["Na segunda,","ele quis","*desistir.*"],98),(["Na terceira,","parou de *brigar*","com o mar."],98),
(["*Abriu a vela*","e deixou o","vento ajudar."],98),(["E foi *subindo,*","uma onda","de cada vez."],98),(["Na sétima,","ele viu o *ano*","*novo* chegar."],98),(["O medo não","sumiu. Só ficou","*pequeno.*"],98),(["Qual *onda*","você quer","vencer agora?"],104)]
def text(c,t):
    for n,(ls,sz) in enumerate(TX):
        a=A[n]-.12 if n else 0; b=A[n+1]-.12 if n+1<len(TX) else 99
        if t<a or t>=b: continue
        c.select_font_face("Poppins",C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD); c.set_font_size(sz)
        out=1-sm(b-.16,b,t); y=(500 if n==0 else 515)-(len(ls)-1)*sz*.6+sz*.35; k=0; dr=[]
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
            for o,q in((17,.22),(9,1)): c.new_path(); c.move_to(x,y); c.text_path(w); c.set_source_rgba(*CREAM,q*al); c.set_line_width(o*2); c.stroke()
        for x,y,w,h,al in dr: c.new_path(); c.move_to(x,y); c.set_source_rgba(*(HOT if h else INK),al); c.show_text(w)
FWC=[hx('ff5d73'),hx('ffb52e'),hx('19a99a'),hx('8a5cf0')]
def fireworks(c,t):
    for i in range(9):
        t0=TN+1.6+i*.95; u=(t-t0)/1.7
        if not 0<u<1: continue
        x=[880,170,960,690,110,905,240,980,130][i]; y=[815,850,260,215,240,790,205,300,800][i]; col=FWC[i%4]; e=1-(1-u)**3
        for r,n in((120,14),(68,9)):
            for j in range(n):
                a=2*math.pi*j/n+i; d=r*e; c.set_source_rgba(*mix(col,(1,1,1),.25*(r<100)),(1-u)**.8)
                ell(c,x+d*math.cos(a),y+d*math.sin(a)+50*u*u,15*(1-u)+4,5*(1-u)+2,a); c.fill()
def frame(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(s); v=.35*sm(TS,TS+2,t)+.65*sm(TN,TN+2.2,t)
    bx=float(BX(t)); cam=bx-float(SX(t)); lift=float(np.mean(sea([bx-75,bx,bx+75],t))); cy=.45*float(sea(bx,t)*0+sum(h*math.exp(-((bx-x)/260)**2) for x,h in zip(XW,HW)))
    base=1345+cy; sy=lambda h: base-h
    grad(c,0,0,0,1150,[(0,mix(hx('8fc6cf'),hx('49c5d8'),v)),(.55,mix(hx('c5e4df'),hx('c9efd9'),v)),(1,mix(hx('e9f3e4'),hx('ffe39a'),v))]); c.paint()
    hz=1120+cy*.35
    # sol de 2027
    r=sm(TN,TN+2.4,t)
    if r>0:
        x,y=775,hz+190-368*r; glow(c,x,y,620,hx('fff0a0'),.95*r)
        c.save(); c.translate(x,y); c.rotate(t*.15)
        for i in range(16): c.rotate(math.pi/8); c.new_path(); c.move_to(168,-17); c.line_to(212+13*math.sin(t*2.5+i*2),0); c.line_to(168,17); c.close_path(); c.set_source_rgb(*hx('ffae2b')); c.fill()
        c.restore(); c.new_path(); c.arc(x,y,152,0,7); c.set_source_rgb(*hx('ffc934')); c.fill()
        c.select_font_face("Poppins",C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD); c.set_font_size(92); w=c.text_extents("2027")[4]; c.move_to(x-w/2,y+32); c.set_source_rgb(*hx('b8401f')); c.show_text("2027")
    fireworks(c,t)
    g=mix(hx('7fa3ad'),hx('ffffff'),v)
    for i,(y,sp,q) in enumerate([(205,.10,1.25),(300,.16,.85),(905,.07,.9),(800,.12,.7)]): cloud(c,1300-((cam*sp*2+1400+i*430+t*14)%1600),y+cy*.2,q,g,.72)
    # morros da praia ao longe
    grad(c,0,hz-10,0,hz+260,[(0,mix(hx('6fb0b5'),hx('4fcfc0'),v)),(1,mix(hx('2f8194'),hx('17a3ad'),v))]); c.rectangle(0,hz,W,900); c.fill()
    of=(1-sm(TC[5],TC[6]+2,t))*900
    for x0,w,hh,col in((-150,520,120,'5fa58f'),(120,420,80,'7dbd93')):
        c.new_path(); c.move_to(x0-of,hz+4); c.curve_to(x0+w*.25-of,hz-hh*1.3,x0+w*.7-of,hz-hh*1.3,x0+w-of,hz+4); c.close_path(); c.set_source_rgb(*hx(col)); c.fill()
    for i in range(7):
        x=20+i*58-of; hh=30+(i*37%26); c.set_source_rgb(*[hx('fff3df'),hx('ff9f7a'),hx('ffd873')][i%3]); c.rectangle(x,hz-hh,38,hh+3); c.fill()
        c.new_path(); c.move_to(x-5,hz-hh); c.line_to(x+19,hz-hh-22); c.line_to(x+43,hz-hh); c.close_path(); c.set_source_rgb(*hx('c8503f')); c.fill()
    for i in range(16):
        x=(i*173-cam*.18)%1240-80; y=hz+22+(i*41%120); c.set_source_rgba(1,1,1,.38); ell(c,x,y,34+i%4*9,3.5); c.fill()
    # mar
    px=np.arange(-40,W+41,10); X=px+cam; h=sea(X,t)
    def fill(off,k,col):
        c.new_path(); c.move_to(-40,2000)
        for x,q in zip(px,h): c.line_to(x,sy(q*k)+off)
        c.line_to(W+40,2000); c.close_path(); c.set_source(col) if isinstance(col,C.Pattern) else c.set_source_rgba(*col); c.fill()
    deep=mix(hx('12607f'),hx('0b7f97'),v); lite=mix(hx('2b93a6'),hx('1fc0b8'),v)
    # labio da onda, antes de o barco chegar
    for i,(x0,a) in enumerate(zip(XW,HW)):
        x=x0-cam
        if not -400<x<W+420: continue
        L=sm(200,400,x0-bx); y=sy(a)
        if L>.01 and i<7:
            q=L*(1.18 if i in(0,1,2) else .8); m=8*math.sin(t*3+i)
            c.save(); c.translate(x,y); c.scale(q,q)
            c.new_path(); c.move_to(130,60); c.curve_to(70,-55,-90,-95,-172,12+m); c.curve_to(-190,45+m,-182,72+m,-170,86+m); c.curve_to(-140,30,-85,20,-62,120); c.line_to(130,120); c.close_path(); c.set_source_rgb(*mix(lite,(1,1,1),.12)); c.fill()
            c.set_source_rgb(1,1,1)
            for j,(fx,fy,fr) in enumerate(((-172,84,21),(-184,56,26),(-170,24,28),(-140,-4,28),(-102,-24,26),(-60,-32,23),(-18,-28,19),(20,-14,15),(-160,112,12),(-196,96,10))): c.new_path(); c.arc(fx+3*math.sin(t*5+j),fy+m*(1 if j<4 else .3),fr*(1+.08*math.sin(t*6+j*2)),0,7); c.fill()
            c.restore()
    fill(0,1,(*lite,1))
    # peixinhos
    for i,t0 in enumerate((TS+.9,TC[3]+.35,TC[4]+.35,TC[5]+.3,A[7]+1.3,A[8]+.5,A[8]+2.2)):
        u=(t-t0)/1.05
        if 0<u<1:
            x0=[790,780,830,800,880,900,860][i]; x=x0+130*(u-.5); y=base-80-250*4*u*(1-u)*.8+40
            c.save(); c.translate(x,y); c.rotate(1.1*(2*u-1)); col=FWC[(i+1)%4]
            ell(c,0,0,46,24); c.set_source_rgb(*col); c.fill(); c.new_path(); c.move_to(-38,0); c.line_to(-74,-24); c.line_to(-74,24); c.close_path(); c.fill()
            ell(c,20,-5,7,8); c.set_source_rgb(1,1,1); c.fill(); ell(c,22,-5,4,5); c.set_source_rgb(*INK); c.fill(); c.restore()
    # respingos quando o barco vence cada crista
    for i,tc in enumerate(TC):
        u=(t-tc+.12)/1.0
        if 0<u<1:
            q=random.Random(i)
            for j in range(24):
                a=-math.pi*(.12+.76*q.random()); sp=190+260*q.random(); x=XW[i]-cam+sp*u*math.cos(a)*1.1; y=sy(HW[i])+30+sp*u*math.sin(a)*1.2+430*u*u
                c.set_source_rgba(1,1,1,.95*(1-u)); c.new_path(); c.arc(x,y,(6+9*q.random())*(1-.5*u),0,7); c.fill()
    # barco
    sl=float(sea(bx+110,t)-sea(bx-110,t))/220; rot=-math.atan(sl)*.72+.05*math.sin(t*2.2)
    e=t-TC[0]; rot+=(.55*math.exp(-e*1.5)*math.sin(e*6.5) if e>0 else 0)
    face=1-2*(sm(A[2]+.15,A[2]+.45,t)-sm(A[2]+1.25,A[2]+1.55,t))
    op=back(TS,TS+.9,t) if t>TS else 0; hap=.08+.3*sm(A[3]+.3,A[3]+1.4,t)+.35*sm(TS,TS+.7,t)+.27*sm(TN,TN+1,t); hap-=.0
    calm=sm(TM-.3,TM+.6,t); fs=1.22-.22*sm(A[3],A[3]+1.5,t)-.2*sm(TS,TS+1,t)-.30*back(TM-.3,TM+.5,t)*(t>TM-.3)
    c.save(); c.translate(float(SX(t)),sy(lift)-26); c.rotate(rot); c.scale(1.12*(face if abs(face)>.06 else .06),1.12)
    boat(c,t,hap,op); c.save(); c.translate(-108,-150-62*fs+36*calm); fear(c,t,fs,calm); c.restore(); c.restore()
    # agua da frente
    g2=C.LinearGradient(0,base-260,0,1920); g2.add_color_stop_rgba(0,*mix(lite,deep,.25),.97); g2.add_color_stop_rgba(.45,*mix(lite,deep,.7),1); g2.add_color_stop_rgba(1,*mix(deep,(0,.1,.25),.35),1); fill(30,1,g2)
    for j in range(1,6): fill(30+j*92,1-.17*j,(*(mix(lite,(1,1,1),.2) if j%2 else deep),.10))
    # espuma na superficie e na crista
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(1,1,1,.9); c.set_line_width(9); c.new_path()
    for x,q in zip(px,h): c.line_to(x,sy(q)+30)
    c.stroke()
    for i,(x0,a) in enumerate(zip(XW,HW)):
        x=x0-cam
        if not -300<x<W+300: continue
        c.select_font_face("Poppins",C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD); c.set_font_size(150); w=c.text_extents(str(i+1))[4]
        c.move_to(x+15-w/2,sy(a)+232); c.set_source_rgba(1,1,1,.92); c.show_text(str(i+1))
    q=random.Random(5)
    for i in range(46):
        X0=q.random()*1300; y=1420+q.random()*480; x=(X0-cam*1.0-t*20)%1300-110; c.set_source_rgba(1,1,1,.10+.16*q.random()); ell(c,x,y+cy*.5+8*math.sin(t*2+i),30+30*q.random(),4.5); c.fill()
    # chuva fina no comeco, brilhos no fim
    ra=.5*(1-sm(TS-.3,TS+1,t))
    if ra>0:
        c.set_source_rgba(*hx('5b96a8'),ra); c.set_line_width(4)
        for i in range(52):
            x=(i*211.3-t*260-cam*.3)%1200-40; y=(i*337.7+t*1150)%2000-60
            if 330<y<720: continue
            c.move_to(x,y); c.line_to(x-11,y+46)
        c.stroke()
    if r>0:
        for i in range(24):
            x=(i*197+30*math.sin(t+i))%1080; y=(i*331+t*95)%1500
            if 330<y<730: continue
            c.set_source_rgba(*FWC[i%4],.75*r); c.save(); c.translate(x,y); c.rotate(t*2+i); c.rectangle(-9,-5,18,10); c.fill(); c.restore()
    text(c,t)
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
