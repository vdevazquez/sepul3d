"""Interferencia del vano entre 0540, 0750 y 0817. Lectura directa de los modelos GLB."""
from cables import *
from tendidos import anclas,forma
def mallas():
    for nom,ruta in [('Castillo',D.parent/'Portada.glb'),('Trigo',G.parent/'Referencias/Esquina25_ensayo.glb'),('Barbacana',G/'Norte_ensayo.glb')]:
        for k,p,n,c,uv,f in primitivas(ruta):
            tri=p[f];ok=((tri.min(1)<[54,-6.8,87])&(tri.max(1)>[46,-27,84])).all(1)
            if ok.any():yield nom+' '+k.split(' · ')[0],tri[ok]
def impactos(q,fin,t):
    v=fin-q
    a,b,c=np.transpose(t,(1,0,2));e1=b-a;e2=c-a
    h=np.cross(v,e2)
    det=np.einsum('ij,ij->i',e1,h)
    s=q-a
    g=np.cross(s,e1)
    with np.errstate(divide='ignore',invalid='ignore'):
        u=np.einsum('ij,ij->i',s,h)/det
        w=(g@v)/det
        d=np.einsum('ij,ij->i',e2,g)/det
    return d[(u>=-1e-8)&(w>=-1e-8)&(u+w<=1.00000001)&(d>=-1e-8)&(d<=1.00000001)]
def colisiones(nombre,m,nodos):
    for k,t in m:
        lo=t.min(1);hi=t.max(1)
        for i,(a,b)in enumerate(zip(nodos,nodos[1:])):
            dentro=((lo<=np.maximum(a,b))&(hi>=np.minimum(a,b))).all(1)
            if not dentro.any():continue
            u=impactos(a,b,t[dentro])
            if len(u):
                for v in u:yield k,i+float(v),(a+v*(b-a))
