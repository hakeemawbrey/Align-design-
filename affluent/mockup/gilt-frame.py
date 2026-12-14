# Renders a carved, burnished gilt frame as a 9-slice PNG for CSS border-image.
import numpy as np
from PIL import Image
W=200; P=120; K=5; N=2*W+P*K        # frame width, ornament period, periods per edge
def blur(a,r):
    n,m=a.shape; fy=np.fft.fftfreq(n)[:,None]; fx=np.fft.fftfreq(m)[None,:]
    return np.real(np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(np.pi*r)**2*(fx**2+fy**2))))
def beads(u,v,uc,r,per):
    d=np.sqrt((u-uc)**2+((v%per)-per/2)**2); return np.sqrt(np.clip(1-(d/r)**2,0,1))
def profile(u,v):
    h=np.zeros_like(u)
    h+=np.where(u<12,.50+u/12*.08,0)                                        # outer lip
    m=(u>=12)&(u<34); h+=np.where(m,.52+.22*beads(u,v,23,10.5,24),0)          # bead and reel
    m=(u>=34)&(u<104); b=np.clip((u-34)/70,0,1)
    gad=np.abs(np.sin(np.pi*(v+b*26)/30))**.6                                  # slanted gadroons
    h+=np.where(m,.55+.42*np.sin(np.pi*b)*(.72+.28*gad),0)                     # great ovolo
    m=(u>=104)&(u<132); h+=np.where(m,.50-.22*np.sin(np.pi*(u-104)/28),0)      # cove
    m=(u>=132)&(u<152); h+=np.where(m,.48+.20*beads(u,v,142,8.5,20),0)         # pearls
    m=(u>=152)&(u<184); c=(u-152)/32; h+=np.where(m,.46-.30*c+.08*np.sin(np.pi*c*2),0)  # inner slope with a fillet
    h+=np.where(u>=184,.12,0)                                                  # sight edge
    return h

def egg(u,v,uc,per):
    w=((v%per)-per/2)/(per*.36); d=((u-uc)/13.)
    e=np.sqrt(np.clip(1-w**2-d**2,0,1))
    dart=np.clip(1-np.abs(((v+per/2)%per)-per/2)/2.2,0,1)*np.clip(1-np.abs(u-uc)/14,0,1)*.5
    return np.maximum(e,dart)
def profileB(u,v):
    h=np.zeros_like(u)
    h+=np.where(u<14,.5+u/14*.06,0)
    m=(u>=14)&(u<46); h+=np.where(m,.5+.26*egg(u,v,30,30),0)                       # egg and dart
    m=(u>=46)&(u<120); b=(u-46)/74
    rib=np.abs(np.sin(np.pi*(v-(u-46)*.9)/40))**.35*np.abs(np.sin(np.pi*(v+(u-46)*.9)/40))**.35
    h+=np.where(m,.58+.10*np.sin(np.pi*b)+.13*rib*np.sin(np.pi*b)**.5,0)            # ribbon frieze
    m=(u>=120)&(u<140); h+=np.where(m,.5+.16*np.sin(np.pi*(u-120)/20),0)             # torus
    m=(u>=140)&(u<182); c=(u-140)/42; h+=np.where(m,.48-.22*c-.07*np.abs(np.cos(np.pi*v/10))**3,0)  # flutes
    h+=np.where(u>=182,.12,0)
    return h
def profileC(u,v):
    h=np.zeros_like(u)
    h+=np.where(u<22,.48+.2*np.sin(np.pi*u/22),0)                                    # outer torus
    m=(u>=22)&(u<58); h+=np.where(m,.48-.2*np.sin(np.pi*(u-22)/36),0)                 # deep cove
    m=(u>=58)&(u<140); b=(u-58)/82
    punch=(np.sin((u+v)*np.pi/3)*np.sin((u-v)*np.pi/3))
    h+=np.where(m,.58+.06*np.sin(np.pi*b)+.05*punch,0)                               # punched panel
    m=(u>=140)&(u<160); h+=np.where(m,.5+.2*beads(u,v,150,8.5,20),0)                  # beads
    m=(u>=160)&(u<186); c=(u-160)/26; h+=np.where(m,.5-.32*c+.07*np.sin(np.pi*c),0)   # ogee
    h+=np.where(u>=186,.12,0)
    return h

def build(variant):
    global H
    y,x=np.mgrid[0:N,0:N].astype(np.float64)
    dl,dt,dr,db=x,y,N-1-x,N-1-y
    u=np.minimum(np.minimum(dl,dr),np.minimum(dt,db))
    v=np.where(u==dt,x,np.where(u==db,x,y))
    if variant=='a':
        H=profile(u,v)
        # corner shells: a scalloped, ribbed shell opening toward the picture, with scrolls either side
        for cx,cy in [(0,0),(N-1,0),(0,N-1),(N-1,N-1)]:
            sx=1 if cx==0 else -1; sy=1 if cy==0 else -1
            ox=cx+sx*W*.30; oy=cy+sy*W*.30
            dx=x-ox; dy=y-oy; rho=np.sqrt(dx*dx+dy*dy); th=np.arctan2(dy,dx)
            diag=np.arctan2(sy,sx); phi=np.angle(np.exp(1j*(th-diag)))
            Rr=150*(.86+.14*np.abs(np.cos(phi*9)))*np.clip(1.15-np.abs(phi)/1.9,0,1)
            inside=(rho<Rr)&(np.abs(phi)<1.75)
            t=np.clip(rho/np.maximum(Rr,1),0,1)
            ribs=np.abs(np.cos(phi*9))**.45
            shell=(np.sin(np.pi*np.clip(t*1.0,0,1))**.7)*(.55+.45*ribs)*.55+.08*(1-t)
            H=np.where(inside,np.maximum(H,.5+shell),H)
            # scrolls: two curled volutes along the outer edges
            for ex,ey in [(sx*1.0,0),(0,sy*1.0)]:
                vx=ox+ex*125; vy=oy+ey*125
                r2=np.sqrt((x-vx)**2+(y-vy)**2); a2=np.arctan2(y-vy,x-vx)
                spiral=np.abs(np.sin((r2/6.5)-a2))**.5
                H=np.where(r2<30,np.maximum(H,.55+.32*(1-r2/30)*(.5+.5*spiral)),H)
            H+=.22*np.exp(-(rho/18)**2)

    elif variant=='b':
        H=profileB(u,v)
        for cx,cy in [(0,0),(N-1,0),(0,N-1),(N-1,N-1)]:
            ox=cx+(1 if cx==0 else -1)*82; oy=cy+(1 if cy==0 else -1)*82
            r=np.sqrt((x-ox)**2+(y-oy)**2); th=np.arctan2(y-oy,x-ox)
            pet=np.abs(np.cos(th*4))**.6; pet2=np.abs(np.cos(th*4+np.pi/4))**.6
            ros=np.where(r<64,.56+.3*np.sin(np.pi*np.clip(r/64,0,1))*(.6+.4*pet)*(r>26)+.22*np.sin(np.pi*np.clip(r/30,0,1))*(.6+.4*pet2)*(r<=26)+.18*np.exp(-(r/9)**2),0)
            H=np.where(r<64,np.maximum(H,ros),H)
    else:
        H=profileC(u,v)
        for cx,cy in [(0,0),(N-1,0),(0,N-1),(N-1,N-1)]:
            sx=1 if cx==0 else -1; sy=1 if cy==0 else -1
            ox=cx+sx*98; oy=cy+sy*98
            r=np.sqrt((x-ox)**2+(y-oy)**2); th=np.arctan2(y-oy,x-ox)
            leaf=np.abs(np.cos(th*6))**.5
            m=r<(58+12*leaf)
            H=np.where(m,np.maximum(H,.55+.32*np.sin(np.pi*np.clip(r/(58+12*leaf),0,1))**.8*(.55+.45*leaf)+.2*np.exp(-(r/12)**2)),H)
    return u

for variant in 'abc':
    u=build(variant)
    H=np.where(u<0,0,H)
    H=blur(H,1.1)
    Z=H*46
    gy,gx=np.gradient(Z)
    n=np.stack([-gx,-gy,np.ones_like(Z)]); n/=np.linalg.norm(n,axis=0)
    L=np.array([-.45,-.62,.64]); L/=np.linalg.norm(L)
    dif=np.clip(np.tensordot(L,n,1),0,1)
    R=np.stack([2*n[2]*n[0],2*n[2]*n[1],2*n[2]**2-1])
    spec=np.clip(np.tensordot(L,R,1),0,1)**38
    env=.10+.95*np.exp(-((R[1]+.45)/.32)**2)+.45*np.exp(-((R[0]+.35)/.28)**2)+.25*np.exp(-((R[1]-.55)/.25)**2)
    cav=np.clip(blur(H,7)-H,0,None); ao=np.clip(1-cav*9,0.12,1)
    ao2=np.clip(1-np.clip(blur(H,2.2)-H,0,None)*22,0.2,1)
    albedo=np.array([1.0,.80,.40])[:,None,None]
    col=albedo*(.16+.45*dif+.78*env)*ao*ao2 + np.array([1,.95,.78])[:,None,None]*spec*1.8
    # burnish: recesses go brown, high points bright
    col=col*(.82+.3*np.clip(H-.4,0,.6)); col[0]*=1.05; col[2]*=.82
    # sight edge: dark liner
    col=np.where((u>=186)[None],col*.38,col)
    img=np.clip(col.transpose(1,2,0)**(1/1.22)*255,0,255).astype(np.uint8)
    Image.fromarray(img).save(f"frame-gilt-{variant}.jpg",quality=90)
    Image.fromarray(img).crop((0,0,420,420)).save(f'corner-{variant}.png')

    