import sys,site,json;sys.path.append(site.getusersitepackages());sys.path.insert(0,'.')
import herramientas as h, numpy as np, av
for n in sys.argv[1:]:
    r=f'clips/{n}.mp4'
    h.hoja(r,f'build/{n}.jpg',10,480)
    ws=[(float(a),float(b),w) for a,b,w in h.transcribir(r)]
    json.dump(ws,open(f'build/{n}.json','w',encoding='utf-8'),ensure_ascii=False)
    print(' '.join(f'{w}[{a:.2f}]' for a,b,w in ws))
    c=av.open(r); prev=None; t=[]
    for f in c.decode(c.streams.video[0]):
        a=np.asarray(f.to_image().resize((36,64)).convert('L'),dtype=float)
        if prev is not None and np.abs(a-prev).mean()>18: t.append(round(float(f.time),2))
        prev=a
    print('cortes',t)
