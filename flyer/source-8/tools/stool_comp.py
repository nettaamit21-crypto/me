import numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/s/257682467628/scratchpad'
src=np.asarray(Image.open('/home/user/me/flyer/source-8/stool.jpg').convert('RGB')).astype(np.float32)
H,W,_=src.shape
a=np.asarray(Image.open(f'{S}/mask_isnet-general-use.png').convert('L')).astype(np.float32)/255
# keep only the stool (largest blob)
n,lab,st,_=cv2.connectedComponentsWithStats((a>0.5).astype(np.uint8))
big=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); stool=(lab==big)
hull=np.zeros((H,W),np.uint8)
cnts,_=cv2.findContours(stool.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
cv2.fillPoly(hull,[cv2.convexHull(np.vstack(cnts))],1)
P=178; WN=W+P
line=lambda x: 957-0.126*x          # back edge of the table
yy,xx=np.mgrid[0:H,0:WN]
below=(yy>=line(xx))
# ---- table extended on the right by the inpainting model ----
canvas=np.load(f'{S}/table_canvas.npy'); canvas[:,:W-3]=src[:,:W-3]
# even out the filled strip's light/colour with the real wood in the same rows (texture kept)
sd=cv2.dilate(stool.astype(np.uint8),np.ones((15,15))).astype(bool)
tgt=np.zeros((H,3),np.float32); ok=np.zeros(H,bool)
for y in range(H):
    xs=[x for x in range(1135,W-3) if not sd[y,x]]
    if len(xs)>=30: tgt[y]=src[y,xs].mean(0); ok[y]=True
idx=np.arange(H)
for c in range(3): tgt[:,c]=np.interp(idx,idx[ok],tgt[ok,c])
tgt=cv2.GaussianBlur(tgt[:,None,:],(0,0),sigmaX=0.1,sigmaY=30)[:,0,:]
ext=canvas[:,W-3:]
low=cv2.GaussianBlur(ext,(0,0),22)
xs_=np.arange(W-3,WN)
wx=np.clip((xs_-(W+5))/40,0,1)[None,:]
yl=957-0.126*xs_[None,:]
wy=np.clip((idx[:,None]-(yl+6))/20,0,1)*np.clip((1370-idx[:,None])/30,0,1)
w=(wx*wy)[...,None]
canvas[:,W-3:]=ext+w*(tgt[:,None,:]-low)
# the filled strip: a touch of sharpening and grain like the photo, colors untouched
ext=canvas[:,W-3:].copy()
bl=cv2.GaussianBlur(ext,(0,0),1.6); ext=ext+0.8*(ext-bl)
rng0=np.random.default_rng(7); ext+=cv2.GaussianBlur(rng0.normal(0,2.6,ext.shape).astype(np.float32),(0,0),0.6)
wgt=np.clip((np.arange(W-3,WN)-(W-3))/12,0,1)[None,:,None]
canvas[:,W-3:]=canvas[:,W-3:]*(1-wgt)+ext*wgt
# ---- the wall ----
wall=np.zeros((H,WN,3),np.float32)
top=np.array([236,231,223],np.float32); low=np.array([218,211,200],np.float32)
for y in range(H):
    t=min(1,max(0,y/1000)); wall[y]=(1-t)*top+t*low
# light falls off a bit to the right, like the sunlit original
fx=np.linspace(1.0,0.95,WN)[None,:,None]; wall*=fx
rng=np.random.default_rng(3); g=rng.normal(0,1,(H//2+1,WN//2+1)).astype(np.float32)
g=cv2.resize(cv2.GaussianBlur(g,(0,0),0.8),(WN,H))*2.2
wall+=g[...,None]
# shade the wall just above the table edge
d=line(xx)-yy
wall*=(1-0.10*np.exp(-np.clip(d,0,None)/18))[...,None]
# ---- combine: table (below edge) + stool + wall ----
keep=below.astype(np.float32)
# antialias the table edge
keep=np.clip(yy-line(xx)+0.5,0,1).astype(np.float32)
stoolA=np.zeros((H,WN),np.float32); stoolA[:,:W]=np.where(hull>0,np.maximum(a,0),0)
# inside the stool's outline, gaps above the edge are shadow under the seat
gap=np.zeros((H,WN),np.float32); gap[:,:W]=((hull>0)&(a<0.5)).astype(np.float32)
alpha=np.maximum(keep,cv2.erode(stoolA,np.ones((3,3)))) 
out=canvas*alpha[...,None]+wall*(1-alpha[...,None])
# thin contact line where the table meets the wall
edge=np.exp(-((yy-line(xx))**2)/(2*1.2**2))*(yy>line(xx)-3)
out*=(1-0.25*edge*(1-stoolA))[...,None]
Image.fromarray(out.clip(0,255).astype(np.uint8)).save(f'{S}/stool_full.png')
Wc=1160; Hc=round(Wc/(420/470)); L=768-Wc//2; T=226
crop=out[T:T+Hc, L:L+Wc]
Image.fromarray(crop.clip(0,255).astype(np.uint8)).save('/home/user/me/flyer/source-8/stool_wall.jpg',quality=93)
print('crop',L,T,Wc,Hc)
np.save(f'{S}/gap.npy',gap)
print('done',out.shape)
