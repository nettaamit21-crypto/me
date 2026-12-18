import numpy as np, cv2, onnxruntime as ort
from PIL import Image
S='/tmp/claude-0/s/257682467628/scratchpad'
src=np.asarray(Image.open('/home/user/me/flyer/source-8/stool.jpg').convert('RGB')).astype(np.float32)
H,W,_=src.shape
a=np.asarray(Image.open(f'{S}/mask_isnet-general-use.png').convert('L')).astype(np.float32)/255
n,lab,st,_=cv2.connectedComponentsWithStats((a>0.5).astype(np.uint8))
stool=(lab==1+np.argmax(st[1:,cv2.CC_STAT_AREA]))
P=178; WN=W+P
canvas=np.zeros((H,WN,3),np.float32); canvas[:,:W]=src
# context only: cover the concrete above the table edge with wood from lower down
sd=cv2.dilate(stool.astype(np.uint8),np.ones((9,9))).astype(bool)
for x in range(700,W):
    yl=int(957-0.126*x)+3
    for y in range(500,yl):
        if not sd[y,x]: canvas[y,x]=src[min(H-1,y+170),x] if not sd[min(H-1,y+170),x] else src[min(H-1,y+330),x]
hole=np.zeros((H,WN),np.uint8); hole[:,W-3:]=1
seat=np.zeros((H,W),np.uint8); seat[760:900,1100:W]=1
hole[:,:W]|=(cv2.dilate(stool.astype(np.uint8),np.ones((21,21)))&seat)
sess=ort.InferenceSession(f'{S}/models/lama/lama_fp32.onnx',providers=['CPUExecutionProvider'])
x0=WN-512
for y0 in (H-512-388, H-512):          # upper window, then lower window
    img=canvas[y0:y0+512,x0:x0+512]/255.0
    m=hole[y0:y0+512,x0:x0+512].astype(np.float32)
    out=sess.run(None,{'image':img.transpose(2,0,1)[None].astype(np.float32),'mask':m[None,None]})[0][0].transpose(1,2,0)
    if out.max()<=1.5: out=out*255
    region=canvas[y0:y0+512,x0:x0+512]
    canvas[y0:y0+512,x0:x0+512]=np.where(m[...,None]>0,out,region)
    hole[y0:y0+512,x0:x0+512]=0
    print('window',y0,out.min(),out.max())
np.save(f'{S}/table_canvas.npy',canvas)
Image.fromarray(canvas.clip(0,255).astype(np.uint8)).save(f'{S}/table_canvas.png')
