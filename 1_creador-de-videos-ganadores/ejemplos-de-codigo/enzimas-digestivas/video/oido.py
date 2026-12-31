import sys,site;sys.path.append(site.getusersitepackages());sys.path.insert(0,'.')
import herramientas as h, numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('medium',device='cpu',compute_type='int8')
for n in sys.argv[1:]:
    a=h.audio16k(f'clips/{n}.mp4')
    s,_=m.transcribe(a,language='es',beam_size=5)
    print(n,'| medium:',' '.join(x.text.strip() for x in s))
    # tono medio de la voz por autocorrelación
    f=[]
    for i in range(0,len(a)-1600,800):
        w=a[i:i+1600]
        if np.sqrt((w**2).mean())<0.02: continue
        w=w-w.mean(); c=np.correlate(w,w,'full')[1599:]
        l=c[80:320].argmax()+80
        if c[l]>0.3*c[0]: f.append(16000/l)
    print('   tono mediano Hz',round(float(np.median(f)),0),'p25-p75',round(float(np.percentile(f,25))),round(float(np.percentile(f,75))))
