"""Rayo axial exacto de las tres ópticas de Blender sobre ambas masas de hojas."""
from pathlib import Path
import base64, json, os, numpy as np
R=Path(__file__).resolve().parent
T=Path(os.environ['LADERA_TMP'])
leer=lambda f:json.loads(f.read_text('utf8'))
def lotes(f):
    m=leer(T/f)
    a=np.frombuffer(base64.b64decode(m['alpha']),np.uint8).reshape((m['tam'],m['tam']))/255.
    u=np.array(m['hoja']['uv'],np.float32).reshape(-1,2).astype(float)
    tr=np.array(m['hoja']['tri'],int).reshape(-1,3)
    for nombre,g in zip(['Follaje','Relleno'],m['niveles'][0]['grupos']):
        t=np.array(g,np.float32).reshape(-1,len(u),3).astype(float)
        yield nombre,t[:,tr].reshape(-1,3,3),u[tr],a
def bilineal(uv,A):
    x,y=uv*A.shape[0]-.5
    i,j=int(np.floor(x)),int(np.floor(y))
    u,v=x-i,y-j
    n=len(A)
    return sum((1-u if p==0 else u)*(1-v if q==0 else v)*A[(j+q)%n,(i+p)%n]for p in range(2)for q in range(2))
def rayo(opt,co,grupo,t,uv,A):
    p=np.asarray(opt['xyz']);d=np.array(opt['frente']);d/=np.linalg.norm(d)
    m=t[:,0];b=t[:,1]-m;c=t[:,2]-m
    dot=lambda i,j:np.sum(i*j,axis=1)
    h=np.cross(d,c)
    det=dot(h,b)
    val=np.abs(det)>1.e-14
    det[~val]=1.
    s=p-m
    u=dot(s,h)/det
    q=np.cross(s,b)
    v=dot(q,d)/det
    t=dot(c,q)/det
    for i in np.flatnonzero(val&(t>0)&(u>=0)&(v>=0)&(u+v<=1.)):
        st=np.array([1-u[i]-v[i],u[i],v[i]])@uv[i%len(uv)]
        alpha=bilineal(st,A)
        yield dict(coleccion=co,malla=grupo,cara=int(i),distancia=round(float(t[i]),7),punto=(p+t[i]*d).round(7).tolist(),uv=st.round(7).tolist(),alfa=round(float(alpha),7),visible=bool(alpha>.34))
if __name__=='__main__':
    d=leer(R.parents[1]/'Geometria/Opticas.json')
    claves=['C105','C106','C107']
    banco={k:[]for k in claves}
    for co,file in [('Ramaje','Cierre.tmp.json'),('Ramaje Margen','Follaje.tmp.json')]:
        for g in lotes(file):
            for k in claves:banco[k].extend(rayo(d[k],co,*g))
    for k in claves:
        banco[k].sort(key=lambda q:q['distancia'])
        print(k,len(banco[k]),banco[k][:3],next((x for x in banco[k]if x['visible']),None))
    (Path(os.getenv('SALIDA',str(T)))/'Eje_copas.json').write_text(json.dumps(banco,ensure_ascii=False,indent=1)+'\n')
