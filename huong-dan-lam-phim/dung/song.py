# wave.json: độ to của giọng theo từng 1/100 giây, để vẽ sóng âm ở bước 3
import wave,json,numpy as np
w=wave.open('voice.wav');a=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768;n=480
a=a[:len(a)//n*n].reshape(-1,n);r=np.sqrt((a**2).mean(1));json.dump([round(float(x),3) for x in np.clip(r/np.percentile(r,97),0,1)],open('wave.json','w'))
