# thu giọng từng câu, ghép thành voice.wav + data.json (mốc giờ từng mẩu phụ đề)
import asyncio,edge_tts,os,json,re,hashlib,subprocess,sys
import numpy as np
RATE=int(os.environ.get('RATE','12')); SR=48000
L=[l.rstrip('\n') for l in open('kb.txt') if l.strip() and not l.startswith('#')]
P=[]
for l in L:
    m=re.search(r'@([\d.]+)$',l); gap=float(m.group(1)) if m else 0
    if m: l=l[:m.start()]
    ch=l.split('|')
    disp=[re.sub(r'\{.*?\}','',c).strip() for c in ch]
    say=[re.sub(r'([^\s*{]+)\{(.*?)\}',r'\2',c).replace('*','').strip() for c in ch]
    P.append(dict(disp=disp,say=say,gap=gap))
async def one(p,s):
    t=' '.join(p['say']); k=hashlib.md5(f'{t}{RATE}'.encode()).hexdigest()[:12]; f=f'part/{k}'
    p['f']=f
    async with s:
        for a in range(12):
            if os.path.exists(f+'.json'): break
            try:
                async def go():
                    c=edge_tts.Communicate(t,"vi-VN-NamMinhNeural",rate=f"{RATE:+d}%",boundary="WordBoundary",proxy=os.environ.get("HTTPS_PROXY"))
                    au=b'';w=[]
                    async for x in c.stream():
                        if x['type']=='audio': au+=x['data']
                        else: w.append([x['text'],x['offset']/1e7,x['duration']/1e7])
                    assert len(au)>1000 and w
                    open(f+'.mp3','wb').write(au); json.dump(w,open(f+'.json','w'),ensure_ascii=False)
                await asyncio.wait_for(go(),20)
            except Exception as e: print('thu lai',type(e).__name__,t[:30]); await asyncio.sleep(2)
async def main():
    s=asyncio.Semaphore(4); await asyncio.gather(*[one(p,s) for p in P])
asyncio.run(main())
norm=lambda s: re.sub(r'[\W_]+','',s.lower())
T=1.15; out=[]; segs=[]
for i,p in enumerate(P):
    w=json.load(open(p['f']+'.json'))
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p['f']+'.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,dtype=np.float32).copy()
    st=max(0,w[0][1]-.06); en=min(len(a)/SR,w[-1][1]+w[-1][2]+.22)
    a=a[int(st*SR):int(en*SR)]; n=int(.02*SR); a[:n]*=np.linspace(0,1,n); n=int(.08*SR); a[-n:]*=np.linspace(1,0,n)
    # mốc từng mẩu: đếm ký tự
    cum=0; pos=[]
    for t,o,d in w: pos.append((cum,o)); cum+=len(norm(t))
    tot=cum; c0=0; ct=[]
    for s in p['say']:
        o=next((o for q,o in pos if q>=c0),None)
        if o is None: print('LECH',i,s); o=w[-1][1]
        ct.append(round(T+o-st,3)); c0+=len(norm(s))
    if c0!=tot: print('LECH TONG',i,c0,tot,[x[0] for x in w])
    out.append(dict(i=i,chunks=p['disp'],t=ct,start=round(T,3),end=round(T+len(a)/SR,3),words=[[t,round(T+o-st,3)] for t,o,d in w]))
    segs.append((T,a)); T+=len(a)/SR+.24+p['gap']
DUR=round(T+.2,2); v=np.zeros(int(DUR*SR),np.float32)
for t,a in segs: q=int(t*SR); v[q:q+len(a)]+=a
import wave
with wave.open('voice.wav','wb') as f: f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(v,-1,1)*32767).astype('<i2').tobytes())
json.dump(dict(dur=DUR,lines=out),open('data.json','w'),ensure_ascii=False,indent=0)
print('DUR',DUR,'khung',int(DUR*24)); 
for o in out: print(o['i'],o['start'],o['t'],o['end'],'/'.join(o['chunks']))
