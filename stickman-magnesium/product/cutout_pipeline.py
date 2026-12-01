import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
box=(246,402,873,1616)
orig=np.asarray(Image.open('fr_14.png').convert('RGB').crop(box)).astype(np.float32)/255
cut=np.asarray(Image.open('crop14.png').convert('RGBA'))
A=cut[...,3].astype(np.float32)/255
H,W=A.shape; yy,xx=np.mgrid[0:H,0:W]
r,g,b=orig[...,0],orig[...,1],orig[...,2]
mx=orig.max(-1); mn=orig.min(-1); sat=(mx-mn)/(mx+1e-6)
hsv=cv2.cvtColor((orig*255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32)
skin=((r>g)&(g>b)&(sat>0.2)&(mx>0.4)&(hsv[...,0]<25)).astype(np.uint8)
skin=cv2.dilate(skin,np.ones((5,5),np.uint8))>0
clean=(A>0.9)&~skin
lab,n=ndi.label(clean); sizes=ndi.sum(clean,lab,range(1,n+1)); clean=(lab==1+np.argmax(sizes))
# right edge profile
xr=np.full(H,-1.0); xl=np.full(H,-1.0)
for y in range(H):
    xs=np.where(clean[y])[0]
    if len(xs): xr[y]=xs.max(); xl[y]=xs.min()
rows=np.arange(H)
ref=((rows>=430)&(rows<=680))|((rows>=960)&(rows<=1120))
ok=ref&(xr>0)
p=np.polyfit(rows[ok],xr[ok],1); fit=np.polyval(p,rows)
dev=np.abs(xr-fit)
band=(rows>=600)&(rows<=1000)&(dev>5)
print('edge fit',p,'thumb rows',rows[band].min(),rows[band].max())
y0,y1=rows[band].min()-4,rows[band].max()+4
y1=y1+55
S2=clean.copy()
for y in range(y0,y1+1):
    S2[y,int(xl[y]) if xl[y]>=0 else 0:int(fit[y])+1]=True
R=S2&~clean
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27))
R=cv2.dilate(R.astype(np.uint8),k)>0
R&=S2
R&=(yy>=y0-16)&(yy<=y1+16)&(xx>300)
R=R|(cv2.dilate(R.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(1,151)))>0)&S2&(xx>455)&(yy<=y1+85)&(yy>y1-30)

# purple disc completion by mirroring
purple=clean&(hsv[...,0]>140)&(hsv[...,0]<170)&(sat>0.09)  # opencv hue 0-180: purple ~ 140
purple=cv2.morphologyEx(purple.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
purple=cv2.morphologyEx(purple,cv2.MORPH_CLOSE,np.ones((13,13),np.uint8))>0
lab,n=ndi.label(purple); sizes=ndi.sum(purple,lab,range(1,n+1)); purple=(lab==1+np.argmax(sizes))
print('purple area',purple.sum())
cnts,_=cv2.findContours(purple.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
pts=max(cnts,key=len)
(cx,cy),rad=cv2.minEnclosingCircle(pts); print('disc',cx,cy,rad)
# refine centre using the white vertical/horizontal spokes
wh=(sat<0.16)&(mx>0.84)&clean
d0=np.sqrt((xx-cx)**2+(yy-cy)**2)
vs=[];vys=[]
for y in range(int(cy-rad*0.75),int(cy-15),6):
    row=np.where(wh[y,int(cx-25):int(cx+25)])[0]
    if len(row): vs.append(int(cx-25)+row.mean()); vys.append(y)
for y in range(int(cy+15),int(cy+rad*0.75),6):
    row=np.where(wh[y,int(cx-25):int(cx+25)])[0]
    if len(row): vs.append(int(cx-25)+row.mean()); vys.append(y)
hs=[]
for x in range(int(cx-rad*0.8),int(cx-18),6):
    col=np.where(wh[int(cy-25):int(cy+25),x])[0]
    if len(col): hs.append(int(cy-25)+col.mean())
print('spokes',len(vs),np.median(vs) if vs else None,len(hs),np.median(hs) if hs else None)
tilt=0.0
if len(vs)>8:
    pp=np.polyfit(vys,vs,1); tilt=float(pp[0]); cx=float(np.polyval(pp,cy)); print('spoke line',pp)
if len(hs)>5: cy=float(np.median(hs))
print('centre',cx,cy)
d=np.sqrt((xx-cx)**2+(yy-cy)**2)
discE=d<=(rad-1.5)
Q=discE&(xx>cx)
ring=(d>rad-2)&(d<rad+24)&(xx>cx-8)&(yy<cy+110)&(xx>300)
R=R|ring
Rw=R&~discE   # white-label fill region
img=orig.copy()
known=clean&~R&(sat<0.1)&(mx>0.7)&~discE
xs_=np.where(Rw.any(0))[0]; ys_=np.where(Rw.any(1))[0]
x0_,x1_=max(0,xs_[0]-40),min(W,xs_[-1]+40); y0_,y1_=max(0,ys_[0]-40),min(H,ys_[-1]+40)
sub=(slice(y0_,y1_),slice(x0_,x1_)); Rk=Rw[sub]; Kk=known[sub]
_,(iy2,ix2)=ndi.distance_transform_edt(~Kk,return_indices=True)
cur=np.where(Kk[...,None],orig[sub],orig[sub][iy2,ix2]); kern=np.array([[0,1,0],[1,0,1],[0,1,0]],np.float32)/4
for it in range(4000):
    nb=np.stack([cv2.filter2D(cur[...,c],-1,kern,borderType=cv2.BORDER_REPLICATE) for c in range(3)],-1)
    cur[Rk]=nb[Rk]
img[sub][Rk]=cur[Rk]
# disc: mirror the whole upper-right quadrant from the clean left side
yi,xi=np.where(Q); xm=np.clip(np.round(2*cx-xi),0,W-1).astype(int)
sec=discE&clean&(xx>cx+10)&(yy>cy+10)
xs2=np.clip(np.round(2*cx-xx[sec]),0,W-1).astype(int); ys2=yy[sec]
ratio=np.array([0.95,0.95,0.95]); print('ratio',ratio)
# reflect across the tilted spoke axis
un=np.array([tilt,1.0]); un/=np.linalg.norm(un)
dx_=xx-cx; dy_=yy-cy
t_=dx_*un[0]+dy_*un[1]
px=cx+t_*un[0]; py=cy+t_*un[1]
mapx=(2*px-xx).astype(np.float32); mapy=(2*py-yy).astype(np.float32)
mir=cv2.remap(orig,mapx,mapy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
side=dx_*un[1]-dy_*un[0]
Q2=discE&(side>3.0)
img[Q2]=np.clip(mir[Q2]*ratio,0,1)
Q=Q2; yi,xi=np.where(Q)
rim=Q&(d>rad-9)
yr,xr_=np.where(rim)
sc=(rad-10)/d[yr,xr_]
sy=np.clip(np.round(cy+(yr-cy)*sc).astype(int),0,H-1); sx=np.clip(np.round(cx+(xr_-cx)*sc).astype(int),0,W-1)
img[yr,xr_]=img[sy,sx]
R=R|Q
# feather the reconstruction into the surroundings
soft=cv2.GaussianBlur(R.astype(np.float32),(0,0),2.2)[...,None]
img=orig*(1-soft)+img*soft
img=np.where(R[...,None]|(soft>0.02),img,orig)
# alpha
Sf=cv2.GaussianBlur(S2.astype(np.float32),(0,0),1.0)
alpha=A.copy()
band_mask=(yy>=y0-3)&(yy<=y1+3)&(xx>xl[np.clip(yy,0,H-1)] if False else True)
alpha=np.where((yy>=y0-3)&(yy<=y1+3),np.maximum(Sf*(xx<=fit[yy]+2),A*(xx<fit[yy]-6)),alpha)
alpha=np.clip((alpha-0.12)/0.76,0,1)
alpha=cv2.erode(alpha,np.ones((2,2),np.uint8))
solid=ndi.binary_fill_holes(alpha>0.5)
lab,n=ndi.label(solid); sizes=ndi.sum(solid,lab,range(1,n+1)); solid=(lab==1+np.argmax(sizes))
core=cv2.erode(solid.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))>0
alpha=np.where(core,1.0,alpha).astype(np.float32)
# defringe: replace edge colours (alpha<1) with nearest interior colour
inner=(alpha>0.98)
dist,(iy,ix)=ndi.distance_transform_edt(~inner,return_indices=True)
edge=(alpha<0.98)&(alpha>0)
img[edge]=img[iy[edge],ix[edge]]
rgba=np.dstack([np.clip(img,0,1),alpha])
out=Image.fromarray((rgba*255).astype(np.uint8),'RGBA'); out=out.crop(out.getbbox()); out.save('product_clean.png'); print(out.size)
for name,col in [('dark',(60,60,60,255)),('light',(235,235,235,255))]:
    bgim=Image.new('RGBA',out.size,col); bgim.alpha_composite(out); bgim.convert('RGB').save(f'prev_{name}.jpg')
