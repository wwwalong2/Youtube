# cắt khung từ video quay màn hình, làm mờ tên dự án/khách/tài khoản rồi lưu m/<số khung gốc>.jpg
import cv2,numpy as np,subprocess,os,sys,concurrent.futures as F
SRC='goc.mp4'; W,H=1920,1020
HD=(350,110,410,46); MB=(403,130,335,32)
BANG=[(350,510,285,36),(752,510,285,36),(350,568,190,40),(752,568,620,40)]
L=[HD,(330,356,500,46),(780,604,315,38)]
XL=[(625,2,610,32),(1555,2,110,38)]
# (từ, tới, kiểu cắt, [vùng che])
D=[(0,2.93,'app',[(350,888,210,40),(350,972,320,40)]),
(2.93,4.42,'app',BANG),
(23.6,24.36,'app',[(470,513,325,36),(350,508,112,38),(350,568,112,38),(1271,568,100,38)]),
(24.36,24.6,'app',[MB,(470,513,325,36)]+BANG),(24.6,30,'app',[MB]),(40.5,49.52,'app',[MB]),
(49.45,53.4,'app',[(330,66,300,52),MB]),(53.6,55.99,'app',[MB]),
(55.99,57.9,'app',[MB,(872,430,310,38),(612,614,310,38)]),
(58.3,59.2,'app',[HD,(525,294,375,44),(480,374,335,38)]),(59.5,59.9,'app',[]),
(72.9,75.04,'app',[(845,876,235,32),(668,958,290,34)]),
(81.3,82.95,'app',[HD]),(86.0,92.3,'app',[]),
(123.2,124.55,'app',[HD]),(124.55,126.45,'app',[HD,(350,632,380,56)]),
(143.8,144.43,'app',L),(144.43,151.5,'app',L+[(470,513,420,36)]),
(151.5,155,'app',L+[(450,980,820,40),(1120,115,325,98)]),
(170.5,171.32,'xl',XL),(188.0,189.0,'xl',XL+[(1135,383,160,42)]),(193.84,194.0,'xl',XL),
(197.75,198.66,'xl',XL+[(285,742,305,38)]),(212.5,213.55,'xl',XL)]
# các tờ bản vẽ tủ: mỗi mốc lấy 1 khung
TO=[98.4,99.6,100.8,101.7,103.1,104.7,106.4,107.2,108.3,109.1,110.3,111.2,112.7,113.9,118.0]
for t in TO: D.append((t,t+.03,'app',[(845,843,235,34),(668,926,290,36)]))
def che(im,r):
    x,y,w,h=r; x2,y2=min(W,x+w),min(H,y+h); q=im[y:y2,x:x2]
    a=cv2.resize(q,(max(2,w//26),max(1,h//18)),interpolation=cv2.INTER_AREA); im[y:y2,x:x2]=cv2.resize(a,(x2-x,y2-y),interpolation=cv2.INTER_CUBIC)
def run(s):
    a,b,k,R=s; n0=round(a*30); n=max(1,round(b*30)-n0)
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{max(0,n0/30-.004):.4f}','-i',SRC,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    for i in range(n):
        d=p.stdout.read(W*H*3)
        if len(d)<W*H*3: break
        im=np.frombuffer(d,np.uint8).reshape(H,W,3).copy()
        RR=list(R)
        for r in RR: che(im,r)
        o=im[16:1016,28:1703] if k=='app' else im[0:1000,0:1675]
        cv2.imwrite(f'm/{n0+i:05d}.jpg',o,[cv2.IMWRITE_JPEG_QUALITY,93])
    return s[:3],n
os.makedirs('m',exist_ok=True)
if __name__=='__main__':
    for f in os.listdir('m'): os.remove('m/'+f)
    with F.ThreadPoolExecutor(4) as e:
        for r in e.map(run,D): pass
    print(len(os.listdir('m')),'khung')
