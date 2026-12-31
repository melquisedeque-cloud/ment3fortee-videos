# Sol sonolento cercado de cobrancas: sopra os bilhetes, aparece um pouquinho e clareia o vale sem pressa.
# uso: cena.py s FOLHA.png t1 t2 ... | cena.py v SAIDA.mp4 quadro_ini quadro_fim
import cairocffi as C, numpy as np, cv2, math, sys, subprocess, random
from scipy.interpolate import PchipInterpolator
W,H,F,D=1080,1920,30,29.0
def cl(x): return min(1,max(0,x))
def sm(a,b,x):
    x=cl((x-a)/(b-a)); return x*x*(3-2*x)
def back(a,b,x):
    if x<=a: return 0
    x=cl((x-a)/(b-a))-1; return 1+x*x*(2.7*x+1.7)
def mix(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))
def hx(h): return tuple(int(h[i:i+2],16)/255 for i in(0,2,4))
INK=hx('3b1747'); HOT=hx('d81e5b'); CREAM=hx('fffaf0'); SX=520
SY=PchipInterpolator([0,3.8,5,8,8.7,9.4,12,13.3,16,17.6,20,23,D+1],[1215,1215,1322,1328,1345,1265,1262,1170,1160,1120,1115,1062,1055])
def grad(c,x0,y0,x1,y1,st):
    g=C.LinearGradient(x0,y0,x1,y1)
    for o,col in st: g.add_color_stop_rgb(o,*col)
    c.set_source(g)
def glow(c,x,y,r,col,a):
    g=C.RadialGradient(x,y,0,x,y,r)
    for o,k in((0,1),(.45,.45),(1,0)): g.add_color_stop_rgba(o,*col,a*k)
    c.set_source(g); c.rectangle(x-r,y-r,2*r,2*r); c.fill()
def ell(c,x,y,a,b,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(a,max(b,.01)); c.new_path(); c.arc(0,0,1,0,7); c.restore()
def rr(c,x,y,w,h,r):
    c.new_path(); c.arc(x+w-r,y+r,r,-1.571,0); c.arc(x+w-r,y+h-r,r,0,1.571); c.arc(x+r,y+h-r,r,1.571,3.142); c.arc(x+r,y+r,r,3.142,4.713); c.close_path()
def font(c,s): c.select_font_face("Poppins",C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD); c.set_font_size(s)
def cloud(c,x,y,s,col,a):
    c.push_group(); c.set_source_rgb(*col)
    for dx,dy,r in((-90,10,48),(-35,-18,66),(38,-10,58),(95,14,42)): c.new_path(); c.arc(x+dx*s,y+dy*s,r*s,0,7); c.fill()
    c.rectangle(x-90*s,y+8*s,185*s,48*s); c.fill(); c.pop_group_to_source(); c.paint_with_alpha(a)
def sun(c,t):
    x,y=SX,float(SY(t)); R=205; wake=sm(8.25,8.85,t); worry=sm(4.3,5,t)*(1-sm(8.3,8.9,t)); up=sm(12,13.4,t); full=sm(20,23.2,t)
    y+=7*math.sin(t*1.8)
    ray=.35+.2*wake+.25*up+.2*full
    glow(c,x,y,R*(2.2+1.9*ray),hx('fff0a8'),.55+.4*ray)
    c.save(); c.translate(x,y); c.translate(4*math.sin(t*38)*worry,0); sq=1+.018*math.sin(t*2.3)
    puff=sm(8.05,8.55,t)*(1-sm(8.6,8.9,t)); c.scale(sq+.07*puff,2-sq-.02*puff)
    c.save(); c.rotate(t*.16); c.set_line_join(C.LINE_JOIN_ROUND)
    for i in range(16):
        c.rotate(math.pi/8); L=(34+105*ray*(1 if i%2 else .66))+9*math.sin(t*2.6+i*2.1)
        c.new_path(); c.move_to(R+12,-27); c.curve_to(R+22+L*.6,-17,R+14+L,-6,R+16+L,0); c.curve_to(R+14+L,6,R+22+L*.6,17,R+12,27); c.close_path()
        c.set_source_rgb(*(hx('ff9a2e') if i%2 else hx('ffb937'))); c.fill()
    c.restore()
    c.new_path(); c.arc(0,0,R,0,7); grad(c,0,-R,0,R,[(0,hx('ffe066')),(1,hx('ffbb2e'))]); c.fill()
    ink=hx('5a2416'); c.set_line_cap(C.LINE_CAP_ROUND)
    # olhos: um entreaberto no comeco, assustados com a cobranca, felizes no fim
    blink=0 if (t%3.3)>.13 or t<1 else 1
    for q in(-1,1):
        ex=q*72; ey=-34
        op=(.52+.05*math.sin(t*2) if q>0 else .16)*(1-worry)*(1-wake)+1.0*worry+.92*wake*(1-worry); op*=1-.9*blink; op=min(op,1)
        ell(c,q*124,40,31,21); c.set_source_rgba(1,.42,.34,.55); c.fill()
        if full>.6 and t>23.2:
            c.set_source_rgb(*ink); c.set_line_width(13); c.new_path(); c.arc(ex,ey+10,34,math.pi*1.12,math.pi*1.88); c.stroke(); continue
        ell(c,ex,ey,42,50); c.save(); c.clip()
        c.set_source_rgb(1,1,1); c.paint(); lx=10*math.sin(t*2.7)*worry+(0 if worry>.3 else 4); ly=6-10*worry-6*up
        ell(c,ex+lx,ey+ly,24,29); c.set_source_rgb(*ink); c.fill(); ell(c,ex+lx+8,ey+ly-11,8,9); c.set_source_rgb(1,1,1); c.fill()
        c.set_source_rgb(*hx('f7a62c')); lid=ey-50+100*(1-op); c.rectangle(ex-60,ey-60,120,lid-ey+60); c.fill()
        c.set_source_rgb(*ink); c.set_line_width(9)
        if op<.97: c.move_to(ex-60,lid); c.line_to(ex+60,lid); c.stroke()
        c.restore()
        c.set_source_rgb(*ink); c.set_line_width(10); k=16*worry-6*wake*(1-worry); c.new_path(); c.move_to(ex-q*30,ey-68-k); c.curve_to(ex-q*8,ey-78-k*.8,ex+q*16,ey-74+k*.2,ex+q*34,ey-62+k*.5); c.stroke()
    c.set_source_rgb(*ink)
    if t<4.3: # bocejo
        o=.55+.45*math.sin(t*1.6+.9); ell(c,0,66,26+10*o,16+30*o); c.fill(); ell(c,0,66+18*o,18+4*o,9*o); c.set_source_rgb(*hx('f0605a')); c.fill()
    elif t<8.95:
        if puff>.05 or t>8.55: ell(c,0,62,19,22); c.fill()
        else: c.set_line_width(11); c.new_path(); c.move_to(-42,70); c.curve_to(-26,50,-14,86,0,68); c.curve_to(14,50,26,86,42,68); c.stroke()
    else:
        k=sm(8.9,9.6,t)*(.5+.25*up+.25*full); c.new_path(); c.move_to(-58,40); c.curve_to(-40,40+75*k,40,40+75*k,58,40)
        if k>.6: c.close_path(); c.fill(); ell(c,0,40+46*k,22,9*k); c.set_source_rgb(*hx('f0605a')); c.fill()
        else: c.set_line_width(12); c.stroke()
    # touca de dormir, voa quando ele aparece
    u=max(0,t-12.15); c.save(); c.translate(520*u,-330*u+300*u*u); c.rotate(-.24+2.6*u); sw=12*math.sin(t*1.7)
    if u<2:
        c.new_path(); c.move_to(-140,-138); c.curve_to(-95,-265,30,-325,150,-262); c.curve_to(215,-225,236+sw,-165,232+sw,-120); c.curve_to(205,-165,170,-180,138,-138); c.close_path(); c.save(); c.clip()
        c.set_source_rgb(*hx('5a62d6')); c.paint(); c.set_source_rgb(*hx('8c95f5')); c.set_line_width(24)
        for i in range(6): c.new_path(); c.move_to(-150+i*78,-100); c.line_to(-60+i*78,-340); c.stroke()
        c.restore(); c.new_path(); c.arc(232+sw,-106,31,0,7); c.set_source_rgb(*CREAM); c.fill()
        c.set_line_width(46); c.new_path(); c.move_to(-138,-134); c.curve_to(-60,-176,60,-176,138,-134); c.stroke()
    c.restore(); c.restore()
HA=lambda x: 1372+26*np.sin(x/230+.6)+10*np.sin(x/90)
HB=lambda x: 1488-34*np.sin(x/260+3.4)+12*np.sin(x/110+1)
HC=lambda x: 1690+22*np.sin(x/200+2)
def hill(c,f,cols,ybot):
    c.new_path(); c.move_to(-300,2300)
    for x in range(-300,W+301,12): c.line_to(x,float(f(x)))
    c.line_to(W+300,2300); c.close_path(); grad(c,0,ybot-330,0,ybot,cols); c.fill()
FL=[(120,1575,.9,18.0),(300,1640,1.12,18.7),(495,1585,.95,19.3),(690,1650,1.1,20.1),(880,1590,.9,20.8),(1010,1660,1,21.4)]
def land(c,t,w):
    """w=0 vale ainda na sombra, w=1 vale iluminado"""
    P=lambda a,b: hx(b if w else a)
    hill(c,HA,[(0,P('a58ac9','9ad86b')),(1,P('8a70b5','5fbf6a'))],1650)
    for i in range(9):
        x=-150+i*165; y=float(HA(x)); s=.7+.35*((i*7)%3)/2
        if 300<x<760: continue
        c.set_source_rgb(*P('75609f','3fa35c')); c.new_path(); c.arc(x,y-34*s,40*s,0,7); c.fill(); c.new_path(); c.arc(x+38*s,y-20*s,30*s,0,7); c.fill()
    hill(c,HB,[(0,P('7d64ab','ffd95e')),(.45,P('715a9f','c6dc58')),(1,P('5f4a8e','63bb58'))],1800)
    c.set_line_width(5)
    for i in range(1,5): # sulcos
        c.new_path(); [c.line_to(x,float(HB(x))+i*i*9+18*i) for x in range(-300,W+301,20)]; c.set_source_rgba(*P('4f3c7d','4fa84f'),.28); c.stroke()
    # casinha
    x=800; y=float(HB(x))+14; wk=back(16.9,17.7,t)
    for i in range(5): # fumaca
        u=(t*.32+i/5)%1; a=sm(17,18.5,t)*(1-u)*.8
        c.new_path(); c.arc(x+74+30*math.sin(u*4+i),y-255-170*u,14+26*u,0,7); c.set_source_rgba(1,1,1,a); c.fill()
    c.set_source_rgb(*P('7a5088','c9583f')); c.rectangle(x+56,y-250,36,80); c.fill()
    c.set_source_rgb(*P('b79fd0','fff4dc')); c.rectangle(x-112,y-150,224,156); c.fill()
    c.new_path(); c.move_to(x-142,y-142); c.line_to(x-78,y-236); c.line_to(x+78,y-236); c.line_to(x+142,y-142); c.close_path(); c.set_source_rgb(*P('80528f','ee6a4a')); c.fill()
    c.set_source_rgb(*P('6a4a86','2f9fae')); c.rectangle(x+36,y-104,54,110); c.fill()
    wx,wy=x-44,y-76
    c.set_source_rgb(*mix(P('54407c','54407c'),hx('ffe574'),cl(wk))); c.rectangle(wx-40,wy-38,80,76); c.fill()
    if wk>0: # morador acorda e se espreguica
        c.save(); c.rectangle(wx-40,wy-90,80,128); c.clip(); yy=wy+52-46*sm(17.5,18.3,t); c.set_line_cap(C.LINE_CAP_ROUND)
        c.set_source_rgb(*hx('8a4f33')); c.set_line_width(11); a=10*math.sin(t*4)
        for q in(-1,1): c.move_to(wx+q*14,yy+22); c.line_to(wx+q*32,yy-14+a*q*.6); c.stroke()
        c.new_path(); c.arc(wx,yy,22,0,7); c.fill(); c.set_source_rgb(*hx('3a1d16')); c.new_path(); c.arc(wx,yy-5,23,3.2,6.22); c.fill()
        for q in(-1,1): c.new_path(); c.arc(wx+q*8,yy+3,3,0,7); c.fill()
        c.set_line_width(3); c.new_path(); c.arc(wx,yy+7,6,.3,2.8); c.stroke(); c.restore()
    c.set_source_rgb(*P('6a4a86','2f9fae')); k=cl(wk)
    c.rectangle(wx-40-44*k,wy-40,40,80); c.fill(); c.rectangle(wx+42*k,wy-40,34,80)
    c.fill()
    hill(c,HC,[(0,P('5a4588','58b85c')),(1,P('3f2f6b','1f8a55'))],1960)
    q=random.Random(3); c.set_line_cap(C.LINE_CAP_ROUND)
    for i in range(70):
        x=q.random()*1400-160; y=float(HC(x))+q.random()*230; h=16+q.random()*20; c.set_source_rgb(*P('6f5a9f','8fdc6a')); c.set_line_width(5); c.move_to(x,y); c.line_to(x+6*math.sin(t*1.8+i),y-h); c.stroke()
    for i,(x,y,s,t0) in enumerate(FL): # girassois
        o=back(t0,t0+.9,t); lean=.55*(1-cl(o))*(1 if i%2 else -1)+.05*math.sin(t*1.7+i)
        c.set_source_rgb(*P('57518c','2f9a4a')); c.set_line_width(15*s); yb=1960; hx_=x+90*math.sin(lean); hy=y+70*(1-cl(o))
        c.new_path(); c.move_to(x,yb); c.curve_to(x,yb-150,x,hy+60,hx_,hy); c.stroke()
        for z in(-1,1): ell(c,x+z*40*s,1790+z*14,42*s,17*s,-z*.5+.06*math.sin(t*2+i)); c.fill()
        c.save(); c.translate(hx_,hy); c.rotate(lean*1.6+.08*math.sin(t*1.4+i)); c.scale(s,s)
        if o<.98 or True:
            n=14
            for lay,L in((0,84),(1,66)):
                for j in range(n):
                    c.save(); c.rotate(2*math.pi*(j+.5*lay)/n); g=.22+.78*o; ell(c,(26+L*.55)*g,0,L*.52*g,15*(.5+.5*o)); c.set_source_rgb(*mix(P('8d6fae','6fb04e'),P('d59ac0',['ffb21f','ffd23c'][lay]),cl(o))); c.fill(); c.restore()
        c.new_path(); c.arc(0,0,20+20*cl(o),0,7); c.set_source_rgb(*P('5b3a6b','7a3f1f')); c.fill()
        if o>.6:
            c.set_source_rgb(*P('d59ac0','ffe9b0'))
            for z in(-1,1): c.new_path(); c.arc(z*13,-5,4.5,0,7); c.fill()
            c.set_line_width(4.5); c.new_path(); c.arc(0,6,12,.35,2.8); c.stroke()
        c.restore()
def clock(c,t):
    ring=1-sm(8.6,9.3,t); x=222; y=float(HA(x))-70; c.save(); c.translate(x+5*math.sin(t*55)*ring,y+22*sm(9,10,t)*0-abs(math.sin(t*9))*10*ring); c.rotate(.10*math.sin(t*47)*ring-.05); c.scale(.98,.98)
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgb(*hx('8c1f4d')); c.set_line_width(15)
    for q in(-1,1): c.move_to(q*42,52); c.line_to(q*60,82); c.stroke()
    c.set_source_rgb(*hx('ffb52e'))
    for q in(-1,1): ell(c,q*46,-72,35,25,q*.65); c.fill()
    c.new_path(); c.arc(0,0,76,0,7); c.set_source_rgb(*hx('ec2f63')); c.fill(); c.new_path(); c.arc(0,0,57,0,7); c.set_source_rgb(*CREAM); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(9); c.move_to(0,0); c.line_to(0,-36); c.stroke(); c.move_to(0,0); c.line_to(24,14); c.stroke()
    if ring>.1:
        c.set_source_rgba(*hx('ec2f63'),ring); c.set_line_width(9)
        for q in(-1,1):
            for k in(0,1): r=112+k*24+6*math.sin(t*20); c.new_path(); c.arc(0,-30,r,-1.57+q*.75-.2,-1.57+q*.75+.2); c.stroke()
    c.restore()
NT=[("tudo já!",165,1050,4.25,'ff8fb4'),("correr",880,1040,4.7,'8fe3ff'),("100%",128,1245,5.3,'ffe36b'),("mais!",890,1215,5.8,'c3f07a'),("perfeito",345,960,6.4,'ffb27a'),("rápido",735,975,6.9,'d6b3ff')]
def notes(c,t):
    for i,(s,x,y,t0,col) in enumerate(NT):
        if t<t0 or t>10.6: continue
        p=back(t0,t0+.6,t); sd=-1 if x<SX else 1; X=x+sd*(1-p)*520; Y=y+10*math.sin(t*3+i*1.3); rot=(.12*(-1)**i)+.06*math.sin(t*4+i)
        u=max(0,t-8.6-.04*i)
        if u: X+=sd*(900*u+300*u*u); Y+=-150*u+60*math.sin(u*9+i); rot+=sd*5*u
        c.save(); c.translate(X,Y); c.rotate(rot); rr(c,-98,-60,204,136,12); c.set_source_rgba(*INK,.18); c.fill(); rr(c,-102,-68,204,136,12); c.set_source_rgb(*hx(col)); c.fill()
        font(c,42); e=c.text_extents(s); c.move_to(-e[4]/2,14); c.set_source_rgb(*INK); c.show_text(s); c.restore()
    if 8.5<t<9.6: # sopro
        a=math.sin(math.pi*(t-8.5)/1.1); c.set_source_rgba(1,1,1,.85*a); c.set_line_width(11); c.set_line_cap(C.LINE_CAP_ROUND)
        for q in(-1,1):
            for k in range(4):
                u=(t-8.5)*1.1; x=SX+q*(230+420*u+k*26); y=1080+k*62; c.new_path(); c.move_to(x,y); c.curve_to(x+q*60,y-22,x+q*110,y+22,x+q*170,y-6); c.stroke()
TX=[(["Como começar","*2027* sem se","cobrar tanto?"],108),(["Você não precisa","mudar a vida","*inteira hoje.*"],96),(["Olha o sol:","ele não nasce","*de uma vez.*"],100),(["Primeiro, ele","só *aparece*","um pouquinho."],100),(["Depois acorda","*uma janela.*","Uma flor."],100),(["E, sem pressa,","*clareia*","o dia todo."],100),(["Qual vai ser","o seu *pequeno*","*começo?*"],106)]
A=[0,4,8,12,16,20,24]
def text(c,t):
    for n,(ls,sz) in enumerate(TX):
        a=A[n]; b=A[n+1] if n+1<len(TX) else 99
        if t<a or t>=b: continue
        font(c,sz); out=1-sm(b-.16,b,t); y=510-(len(ls)-1)*sz*.6+sz*.35; k=0; dr=[]
        for l in ls:
            hot=False; ws=[]
            for w in l.split(' '):
                h=hot or w.startswith('*'); hot=h and not w.endswith('*'); ws.append((w.strip('*'),h))
            sp=sz*.27; adv=[c.text_extents(w)[4] for w,_ in ws]; tot=sum(adv)+sp*(len(ws)-1); x=508-tot/2
            assert x>=70 and x+tot<=945,(l,x,x+tot)
            for (w,h),ad in zip(ws,adv):
                p=1 if n==0 else sm(0,.32,t-a-k*.08); k+=1; dr.append((x,y+(1-p)*24,w,h,p*out)); x+=ad+sp
            y+=sz*1.18
        c.set_line_join(C.LINE_JOIN_ROUND)
        for o,q in((18,.25),(10,1)):
            for x,y,w,h,al in dr: c.new_path(); c.move_to(x,y); c.text_path(w); c.set_source_rgba(*CREAM,q*al); c.set_line_width(o*2); c.stroke()
        for x,y,w,h,al in dr: c.new_path(); c.move_to(x,y); c.set_source_rgba(*(HOT if h else INK),al); c.show_text(w)
def frame(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(s); d=.12+.13*sm(8.7,10,t)+.25*sm(12,14,t)+.2*sm(16.5,19,t)+.3*sm(20,23.2,t); gl=5*sm(4.3,5.5,t)*(1-sm(8.4,9.2,t))
    def sky(a,b,e): return mix(hx(a),hx(b),d*2) if d<.5 else mix(hx(b),hx(e),d*2-1)
    grad(c,0,0,0,1420,[(0,sky('b9a4ee','a9c4fb','6cc9ff')),(.55,sky('f3bfe0','ffd6c4','c3ecff')),(1,sky('ffc6b0','ffd98a','fff0b3'))]); c.paint()
    Z=1+.24*(1-sm(2.8,6.5,t))+.05*sm(23,29,t); c.save(); c.translate(520,1400); c.scale(Z,Z); c.translate(-520,-1400)
    for i in range(26): # estrelas que somem
        a=(1-sm(.2,.45,d))*(.5+.5*math.sin(t*2+i)); x=(i*211)%1080; y=170+(i*97)%800
        c.set_source_rgba(1,1,.92,a); c.new_path(); c.arc(x,y,3+i%3,0,7); c.fill()
    for i,(y,sp,q) in enumerate([(235,16,1.1),(300,11,.8),(800,20,.8),(900,14,1.0)]): cloud(c,(i*390+140+t*sp)%1500-200,y,q,mix(hx('fbe3f5'),(1,1,1),d),.8)
    if t>17.5: # passaros e borboletas
        c.set_line_cap(C.LINE_CAP_ROUND)
        for i in range(5):
            x=-140+(t-17.5-i*.35)*150; y=905+34*math.sin(i*2.2)-(t-17.5)*8+i*14; f=22*math.sin(t*9+i*1.4); c.set_source_rgb(*INK); c.set_line_width(8); c.new_path(); c.move_to(x-32,y-f); c.curve_to(x-16,y-16-f*.3,x-5,y-6,x,y); c.curve_to(x+5,y-6,x+16,y-16-f*.3,x+32,y-f); c.stroke()
    sun(c,t)
    land(c,t,0); 
    R=0 if t<8.7 else 60*sm(8.7,10,t)+330*sm(12,13.6,t)+240*sm(16.2,18.5,t)+1000*sm(18.5,23,t); sy=float(SY(t))
    if R>5:
        c.push_group(); land(c,t,1); c.pop_group_to_source(); m=C.RadialGradient(SX,sy+100,0,SX,sy+100,R*1.25); m.add_color_stop_rgba(0,0,0,0,1); m.add_color_stop_rgba(.72,0,0,0,1); m.add_color_stop_rgba(1,0,0,0,0); c.mask(m)
    # raio que chega na janela
    b=sm(16.1,16.9,t)*(1-sm(18.6,19.6,t))
    if b>0:
        wx,wy=756,float(HB(800))-62; x0,y0=SX+150,sy+120; e=sm(16.1,16.9,t); x1,y1=x0+(wx-x0)*e,y0+(wy-y0)*e
        c.new_path(); c.move_to(x0-20,y0+20); c.line_to(x0+20,y0-20); c.line_to(x1+34,y1-34); c.line_to(x1-34,y1+34); c.close_path(); c.set_source_rgba(1,.97,.62,.62*b); c.fill(); glow(c,x1,y1,120,hx('fff6b0'),.8*b)
    clock(c,t); c.restore(); notes(c,t)
    if t>20.5:
        for i in range(5):
            x=150+i*190+60*math.sin(t*.9+i*2); y=1500+50*math.sin(t*1.5+i*1.7); a=sm(20.5,21.5,t); f=abs(math.sin(t*8+i)); c.set_source_rgba(*hx(['ff5f9e','7a5cff','ff8b2e','18b7c9','ff5f9e'][i]),a)
            for q in(-1,1): ell(c,x+q*13*f,y-6,14*f+2,17,q*.4); c.fill(); ell(c,x+q*10*f,y+13,10*f+2,11,-q*.4); c.fill()
            c.set_source_rgba(*INK,a); ell(c,x,y+2,3.5,16); c.fill()
    text(c,t)
    s.flush(); return cv2.cvtColor(np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2RGB)
if __name__=='__main__':
    if sys.argv[1]=='s':
        o=[cv2.resize(cv2.cvtColor(frame(float(x)),cv2.COLOR_RGB2BGR),(486,864),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)]))
    else:
        out,a,b=sys.argv[2],int(sys.argv[3]),min(int(sys.argv[4]),round(D*F))
        p=subprocess.Popen(['ffmpeg']+f'-v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 20 -preset veryfast -threads 1 -pix_fmt yuv420p'.split()+[out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/F).tobytes())
        p.stdin.close(); sys.exit(p.wait())
