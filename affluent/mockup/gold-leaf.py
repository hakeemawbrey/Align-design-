import numpy as np
from PIL import Image, ImageFilter
rng=np.random.default_rng(7)
N=1024; S=128
def tblur(a,r):
    # periodic gaussian blur in the frequency domain, so the tile repeats seamlessly
    n,m=a.shape; fy=np.fft.fftfreq(n)[:,None]; fx=np.fft.fftfreq(m)[None,:]
    k=np.exp(-2*(np.pi*r)**2*(fx**2+fy**2))
    return np.real(np.fft.ifft2(np.fft.fft2(a)*k)).astype(np.float32)
y,x=np.mgrid[0:N,0:N].astype(np.float32)
lum=np.zeros((N,N),np.float32); warm=np.zeros((N,N),np.float32)
rows=N//S
for r in range(rows):
    off=rng.integers(0,S)  # each row of leaves laid with its own offset
    for c in range(-1,N//S+1):
        x0=(c*S+off)%N; 
        base=rng.normal(0,.04); w=rng.normal(0,.04)
        ang=rng.uniform(0,2*np.pi); g=rng.uniform(.03,.07)
        xs=(np.arange(S)+x0)%N
        yy,xx=np.mgrid[0:S,0:S].astype(np.float32)/S
        grad=(np.cos(ang)*(xx-.5)+np.sin(ang)*(yy-.5))*g*2
        lum[r*S:(r+1)*S][:,xs]=base+grad
        warm[r*S:(r+1)*S][:,xs]=w
        # seam: slight dark/bright line on leaf edge (overlap)
        lum[r*S:(r+1)*S, x0]+= -.07; lum[r*S:(r+1)*S,(x0+1)%N]+=.06
    lum[r*S,:]+=-.10; lum[(r*S+1)%N,:]+=.05
lum=tblur(lum,.8)
# wrinkles: thin creases from stretched noise
cr=rng.normal(0,1,(N,N)).astype(np.float32)
cr=tblur(cr,6); cr=np.abs(cr-np.median(cr)); cr=(cr<.003).astype(np.float32)*-.05
cr=tblur(cr,.6)
# soft mottling and fine grain
mot=tblur(rng.normal(0,1,(N,N)).astype(np.float32),40); mot/=np.abs(mot).max()
grain=tblur(rng.normal(0,1,(N,N)).astype(np.float32),.7)*.035
L=.58+lum+cr+mot*.07+grain
# a few tiny breaks where the bole shows through
br=tblur(rng.normal(0,1,(N,N)).astype(np.float32),3); br=(br>np.quantile(br,.9993)).astype(np.float32); br=tblur(br,1.2)
L=np.clip(L,0,1)
# map luminance to a gold ramp (dark old gold -> pale leaf)
ramp=np.array([[58,36,6],[140,96,20],[204,156,48],[240,204,104],[255,242,186]],np.float32)
t=L*(len(ramp)-1); i=np.clip(t.astype(int),0,len(ramp)-2); f=(t-i)[...,None]
rgb=ramp[i]*(1-f)+ramp[i+1]*f
rgb[...,0]+=warm*60; rgb[...,2]-=warm*40
bole=np.array([120,46,30],np.float32)
rgb=rgb*(1-br[...,None]*.0)+bole*br[...,None]*.0
Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).save('leaf.jpg',quality=86)
Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).resize((512,512)).save('preview.png')
