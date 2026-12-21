# Real-ESRGAN (realesr-general-x4v3) tiled CPU upscale. usage: upscale.py in.png out.png
import sys, torch, numpy as np, time
from PIL import Image
from spandrel import ModelLoader
torch.set_num_threads(4)
m=ModelLoader().load_from_file('/tmp/claude-0/s/367810150951/scratchpad/models/realesr-general-x4v3.pth').model.eval()
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)/255
H,W,_=im.shape; T=384; P=16; sc=4
out=np.zeros((H*sc,W*sc,3),np.float32)
t0=time.time()
with torch.inference_mode():
  for y in range(0,H,T):
    for x in range(0,W,T):
      y0,x0=max(0,y-P),max(0,x-P); y1,x1=min(H,y+T+P),min(W,x+T+P)
      t=torch.from_numpy(im[y0:y1,x0:x1].transpose(2,0,1)[None].copy())
      o=m(t)[0].clamp(0,1).numpy().transpose(1,2,0)
      ty,tx=(y-y0)*sc,(x-x0)*sc; hh=min(T,H-y)*sc; ww=min(T,W-x)*sc
      out[y*sc:y*sc+hh,x*sc:x*sc+ww]=o[ty:ty+hh,tx:tx+ww]
Image.fromarray((out*255+0.5).astype(np.uint8)).save(sys.argv[2])
print('done',W,H,'->',out.shape,round(time.time()-t0,1),'s')
