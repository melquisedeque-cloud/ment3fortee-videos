import cairocffi as C, numpy as np, cv2, math, sys, subprocess, random
W,H,F,D=1080,1920,30,32.0
T0=1.1; S=44; V=4*S/T0
def sm(a,b,x):
    x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def mix(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))
def hx(h): return tuple(int(h[i:i+2],16)/255 for i in(0,2,4))
def ramp(cs,t):
    t=min(.9999,max(0,t))*(len(cs)-1); i=int(t); return mix(hx(cs[i]),hx(cs[i+1]),t-i)
def dawn(t): return .08+.92*sm(3,30,t)
def g(x): return -.24*x+9*math.sin(x/97)+5*math.sin(x/41+1)
def smooth_g(x): return -.24*x
PX,PY=400,1390
rnd=random.Random(4)
stars=[(rnd.random()*W,rnd.random()*1150,rnd.random()*1.7+.5,rnd.random()*6) for _ in range(190)]
def ridge(x,s,a):
    return a*(.55*math.sin(x/310+s)+.3*math.sin(x/127+s*2.3)+.13*math.sin(x/53+s*5)+.05*math.sin(x/19+s*3))
def rock(c,x,y,r,rot,seed,col,rim):
    q=random.Random(seed); n=9
    p=[(r*(.84+.24*q.random())) for _ in range(n)]
    c.save(); c.translate(x,y); c.rotate(rot); c.new_path()
    for i in range(n):
        a=i*2*math.pi/n; c.line_to(p[i]*math.cos(a),p[i]*math.sin(a))
    c.close_path(); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgba(*rim); c.set_line_width(3); c.stroke(); c.restore()
DROP=[13.2,17.2,21.2]
ROCKS=[(-66,-20,40,3),(-60,-78,35,7),(-50,-130,28,11)] # base..topo; o topo cai primeiro
def limb(c,ax,ay,bx,by,l1,l2,bend,w):
    dx,dy=bx-ax,by-ay; d=min(math.hypot(dx,dy),l1+l2-.5); a=math.atan2(dy,dx)
    k=math.acos(max(-1,min(1,(l1*l1+d*d-l2*l2)/(2*l1*d))))*bend
    kx,ky=ax+l1*math.cos(a+k),ay+l1*math.sin(a+k)
    c.set_line_width(w); c.move_to(ax,ay); c.line_to(kx,ky); c.line_to(ax+d*math.cos(a),ay+d*math.sin(a)); c.stroke()
A='ffc46b'
TX=[(0,3.8,["Não comece","2027 antes","de ler *isso.*"],98),
(4,7.8,["Você não está","*atrasado.*"],92),
(8,11.8,["Está *cansado*","de carregar o que","já devia ter soltado."],80),
(12,15.8,["Quem só","te procura","quando *precisa.*"],88),
(16,19.8,["A *culpa* pelo que","você ainda","não sabia."],88),
(20,23.8,["A *pressa* de provar","algo pra quem","nem está olhando."],82),
(24,27.7,["Deixa tudo isso","em *2026.*"],96),
(28,99,["O que você vai","deixar pra *trás?*"],94)]
def text(c,t):
    for n,(a,b,ls,sz) in enumerate(TX):
        if t<a or t>b+.2: continue
        c.select_font_face("Poppins",C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD); c.set_font_size(sz)
        out=1-sm(b-.15,b+.2,t); y=590-(len(ls)-1)*sz*.62; k=0
        for l in ls:
            hot=False; ws=[]
            for w in l.split(' '):
                h=hot or w.startswith('*'); hot=h and not w.endswith('*'); ws.append((w.strip('*'),h))
            sp=sz*.27; adv=[c.text_extents(w)[4] for w,_ in ws]; x=520-(sum(adv)+sp*(len(ws)-1))/2
            for (w,h),ad in zip(ws,adv):
                p=1 if n==0 else sm(0,.4,t-a-k*.11); k+=1
                al=p*out; yy=y+(1-p)*26
                for o,q in((9,.10),(6,.14),(3,.22)):
                    c.move_to(x,yy+3); c.text_path(w); c.set_source_rgba(.02,.03,.1,q*al); c.set_line_width(o*2); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
                c.move_to(x,yy); c.set_source_rgba(*(hx(A) if h else (1,1,1)),al); c.show_text(w); x+=ad+sp
            y+=sz*1.24
def frame(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(s); d=dawn(t); wx=V*t
    gr=C.LinearGradient(0,0,0,1500)
    for o,cs in((0,['060a1c','0b1637','1b3266']),(.45,['0b1431','22305f','44588f']),(.75,['16224a','6a4a78','d98a72']),(1,['24305c','c4736a','ffc98a'])): gr.add_color_stop_rgb(o,*ramp(cs,d))
    c.set_source(gr); c.paint()
    for x,y,r,p in stars:
        al=(1-sm(.35,.85,d))*(.55+.45*math.sin(t*1.7+p))*(1-y/1300)
        if al>.01: c.set_source_rgba(1,1,1,al); c.arc(x,y,r,0,7); c.fill()
    sy=1420-330*sm(12,31,t); sx=760
    gl=C.RadialGradient(sx,sy,0,sx,sy,760); q=sm(.2,1,d)
    gl.add_color_stop_rgba(0,1,.86,.6,.85*q); gl.add_color_stop_rgba(.15,1,.7,.42,.45*q); gl.add_color_stop_rgba(1,1,.5,.35,0)
    c.set_source(gl); c.paint()
    c.set_source_rgba(1,.93,.78,q); c.arc(sx,sy,74,0,7); c.fill()
    for i,(sp,base,a,cs) in enumerate([(.05,1230,120,['111b40','4d4a7c','a87a8c']),(.12,1330,130,['0d1634','37386a','7a5878']),(.25,1450,120,['0a112a','232a55','4a3c62'])]):
        c.move_to(0,H)
        for x in range(0,W+12,9): c.line_to(x,base+ridge(x+wx*sp,i*2.1+1,a)+t*2*(i+1))
        c.line_to(W,H); m=C.LinearGradient(0,base-150,0,base+330); k=ramp(cs,d)
        m.add_color_stop_rgb(0,*k); m.add_color_stop_rgb(1,*mix(k,ramp(['16224a','8a5a78','e0a088'],d),.45)); c.set_source(m); c.fill()
    dk=ramp(['04060f','080a1b','120e20'],d); rim=(1,.76,.48,.75*q+.08)
    Y=lambda x:PY+g(x)-smooth_g(wx); X=lambda x:PX+x-wx
    c.move_to(0,H)
    for sx_ in range(0,W+10,6): c.line_to(sx_,Y(sx_-PX+wx))
    c.line_to(W,H); c.set_source_rgb(*dk); c.fill()
    c.set_line_width(3); c.new_path()
    for sx_ in range(0,W+10,6): c.line_to(sx_,Y(sx_-PX+wx))
    c.set_source_rgba(*rim); c.stroke()
    # capim e pedrinhas
    for i in range(int((wx-PX)//37)-1,int((wx+W-PX)//37)+2):
        r=random.Random(i); x=i*37+r.random()*30
        if r.random()<.6:
            c.set_source_rgb(*dk); c.set_line_width(2.4)
            for j in range(4):
                h=9+r.random()*20; c.move_to(X(x)+j*4,Y(x)+3); c.line_to(X(x)+j*4+(r.random()-.5)*12+3*math.sin(t*2+i),Y(x)-h); c.stroke()
    # caminhante
    n=sum(sm(z,z+.5,t) for z in DROP)
    lean=math.radians(27-7*n); ph=t/T0
    hipx=PX; hipy=PY-112-3*n+4*math.cos(4*math.pi*ph)
    def foot(p):
        p%=1
        if p<.5: fx=S-4*S*p; l=0
        else: u=(p-.5)*2; fx=-S+2*S*(u*u*(3-2*u)); l=26*math.sin(math.pi*u)
        return PX+fx,Y(wx+fx)-l-6
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgb(*dk)
    for o in(.5,0):
        fx,fy=foot(ph+o); limb(c,hipx,hipy,fx,fy,60,62,-1,21); c.set_line_width(14); c.move_to(fx-3,fy); c.line_to(fx+17,fy-4); c.stroke()
    ux,uy=math.sin(lean),-math.cos(lean)
    shx,shy=hipx+ux*92,hipy+uy*92
    c.set_line_width(42); c.move_to(hipx+ux*8,hipy+uy*8); c.line_to(shx-ux*10,shy-uy*10); c.stroke()
    hx_,hy_=shx+ux*40+5,shy+uy*40; c.arc(hx_,hy_,24,0,7); c.fill()
    c.set_source_rgba(*rim); c.set_line_width(3); c.arc(hx_,hy_,23,-1.2,.9); c.stroke()
    # carga
    def pos(i):
        a,b,r,sd=ROCKS[i]; return shx+a+(-b)*ux*.75-8,shy+62+b*.92+ (4*math.cos(4*math.pi*ph)),r,sd
    for i in(0,1,2):
        z=DROP[2-i]
        if t<z:
            x,y,r,sd=pos(i); rock(c,x,y,r,.3*i,sd,dk,rim)
        elif t<z+3:
            u=t-z; a,b,r,sd=ROCKS[i]; w0=V*z
            x0=-66+w0; y0=-150+b*.7+smooth_g(w0); vx=-60
            x=x0+vx*u-40*u*u; gy=g(x)-r*.85
            y=y0-60*u+900*u*u
            if y>gy:
                uh=(60+math.sqrt(3600+3600*max(1,g(x0)-r-y0)))/1800; v=u-uh
                y=gy-abs(math.sin(v*7))*46*math.exp(-3*v)
            rock(c,X(x),PY+y-smooth_g(wx),r,-u*3.2,sd,dk,rim)
    c.set_source_rgb(*dk)
    if n<2.9:
        c.set_line_width(7); c.move_to(shx+14,shy+6); c.curve_to(shx+34,shy+40,shx+10,shy+70,shx-40,shy+80); c.stroke()
    sw=math.sin(2*math.pi*ph)*(10+9*n)
    limb(c,shx,shy+8,hipx+34+sw,hipy-16-4*n,46,46,1,16)
    text(c,t)
    f=1-sm(31.6,32,t)*.0
    s.flush(); a=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)
    a=cv2.cvtColor(a,cv2.COLOR_BGRA2RGB)
    rg=np.random.RandomState(int(t*F)%6); return cv2.add(a.astype(np.int16),NZ[int(t*F)%6]).clip(0,255).astype(np.uint8)
NZ=[np.repeat(np.random.RandomState(i).randint(-3,4,(H,W,1)),3,2).astype(np.int16) for i in range(6)]
def add(a,n): return a
_o=frame
if __name__=='__main__':
    if sys.argv[1]=='s':
        o=[cv2.resize(cv2.cvtColor(frame(float(x)),cv2.COLOR_RGB2BGR),(405,720),interpolation=cv2.INTER_AREA) for x in sys.argv[2:]]
        cv2.imwrite('s.jpg',np.vstack([np.hstack(o[:4]),np.hstack(o[4:8])]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 20 -preset veryfast -threads 1 -pix_fmt yuv420p tmp{a}.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/F).tobytes())
        p.stdin.close(); sys.exit(p.wait())
