# xoá chữ @thandangkechuyen trong clip: dò vị trí từng khung rồi vá chỗ chữ. python xoaten.py <tên> <tập> <bắt đầu> <dài> <rộng>
import cv2,numpy as np,subprocess,sys,os
cv2.setNumThreads(1)
def doc(f,ss,t):
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(ss),'-t',str(t),'-i',f,'-vf','fps=24,scale=1080:1920','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(1080*1920*3)
        if len(b)<1080*1920*3: break
        yield np.frombuffer(b,np.uint8).reshape(1920,1080,3).copy()
def mau():
    if os.path.exists('mau.npy'): return np.load('mau.npy')
    fr=next(doc('../vid/mua-5_phan-1-tap-1.mp4',12,.1)); g=cv2.cvtColor(fr[1230:1310],cv2.COLOR_BGR2GRAY)
    ys,xs=np.where(g>120); m=g[max(0,ys.min()-9):ys.max()+10,max(0,xs.min()-9):xs.max()+10]; np.save('mau.npy',m); return m
T=mau(); chu=(T>110).astype(np.uint8)
vien=cv2.dilate(chu,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
mask=cv2.dilate(chu,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))*255
TT=np.where(chu>0,220,np.where(vien>0,45,128)).astype(np.uint8)  # chữ sáng, viền tối
TT=cv2.GaussianBlur(TT,(3,3),0); H,W=TT.shape
if __name__=='__main__':
    n,v,ss,d,w=sys.argv[1:6]; w=int(w); os.makedirs('clip/'+n,exist_ok=True); F=list(doc(f'../vid/{v}.mp4',ss,d)); P=[]
    for f in F:
        g=cv2.cvtColor(f[1130:1360],cv2.COLOR_BGR2GRAY); r=cv2.matchTemplate(g,TT,cv2.TM_CCOEFF_NORMED,mask=(vien*255)); r=np.nan_to_num(r,nan=-1,posinf=-1,neginf=-1); _,s,_,(x,y)=cv2.minMaxLoc(r); P.append((s,x,y+1130))
    S=np.array([p[0] for p in P]); ok=S>.6; y=int(np.median([p[2] for p,o in zip(P,ok) if o])); i=np.arange(len(P)); X=np.interp(i,i[ok],np.array([p[1] for p in P])[ok])
    X=np.array([np.median(X[max(0,k-3):k+4]) for k in i])
    for k,f in enumerate(F):
        x=int(round(X[k])); a=max(0,y-24); M=np.zeros((H+48,1080),np.uint8); q=mask[:, :max(0,1080-x)]; M[y-a:y-a+H,x:x+q.shape[1]]=q
        f[a:a+H+48]=cv2.inpaint(f[a:a+H+48],M,6,cv2.INPAINT_TELEA); cv2.imwrite(f'clip/{n}/{k+1:04d}.jpg',cv2.resize(f,(w,w*16//9),interpolation=cv2.INTER_AREA),[1,91])
    print(n,len(F),'khung, điểm',S.min().round(2),np.median(S).round(2),'y',y,'x',int(X.min()),int(X.max()),'đoán',int((~ok).sum()))
