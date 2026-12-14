"""Cálculo geométrico de distancias reales cámara-triángulo y cota inferior del cilindro de personaje."""
import sys,json,hashlib,subprocess
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from porosidad import R,B,M,sup,obtener,norma,save,leer
def dot(a,b):return np.sum(a*b,axis=-1)
def contra(p,q):
    # Proyección al plano si las tres coordenadas baricéntricas están dentro. Si queda fuera, medir las aristas.
    a,b,c=np.moveaxis(q,1,0);u=b-a;v=c-a;w=p-a
    uu=dot(u,u);vv=dot(v,v);uv=dot(u,v);uw=dot(u,w);vw=dot(v,w)
    den=uu*vv-uv*uv
    den[den<=1.e-20]=np.nan
    l=(vv*uw-uv*vw)/den;m=(uu*vw-uv*uw)/den
    interior=(l>=0)&(m>=0)&(l+m<=1)
    dist=np.full(len(p),1.e12)
    dist[interior]=norma((w-l[:,None]*u-m[:,None]*v)[interior])
    for i,j in [(a,b),(b,c),(c,a)]:
        dir=j-i
        t=np.clip(dot(dir,p-i)/np.maximum(dot(dir,dir),1.e-22),0.,1.)
        dist=np.minimum(dist,norma(p-i-t[:,None]*dir))
    return dist
def buscar(p,caras):
    # La distancia mínima a cualquier vértice proporciona un límite inicial por arriba.
    arbol=cKDTree(p)
    umbral=arbol.query(caras.reshape(-1,3))[0].min()
    centros=caras.mean(axis=1)
    r=norma(caras-centros[:,None]).max(axis=1)
    optimo=[float('inf'),None,None];n=0
    for i in range(0,len(caras),256):
        conjuntos=arbol.query_ball_point(centros[i:i+256],r[i:i+256]+umbral+1.e-8)
        lon=np.array([len(c)for c in conjuntos],int)
        if lon.max()==0:continue
        idx=np.concatenate(conjuntos).astype(int);n+=len(idx)
        tr=np.repeat(np.arange(i,i+len(conjuntos)),lon)
        d=contra(p[idx],caras[tr]);j=np.argmin(d)
        if d[j]<optimo[0]:
            optimo=[float(d[j]),int(idx[j]),int(tr[j])]
            umbral=d[j]
    return [*optimo,n]
def comparar(muestras,modelo='Curva',guardar=False):
    a=leer('Cierre/Vistas_nativo.json')['recorridos']
    assert len(muestras)==sum(r['pasos']for r in a)
    q=sup(modelo)
    cam,ci=np.unique(muestras[:,5:8],axis=0,return_index=True)
    pie,pi=np.unique(muestras[:,8:11],axis=0,return_index=True)
    rad=.275;z=1.84;nv=21
    control=pie[:,None]+np.linspace([0.,0.,0.],[0.,0.,z],nv)[None]
    def ficha(p):return dict(marcha=int(p[0]),primera_persona=bool(p[1]),suave=bool(p[2]),paso=int(p[3]),pk_m=round(p[4],5),camara_xyz=p[5:8].round(5),pies_xyz=p[8:].round(5))
    niveles=[]
    print('filas y poses únicas de ojo y pie',len(muestras),len(cam),len(pie))
    for j in range(len(q['data']['niveles'])):
        laminas,_=obtener(q,j)
        f=np.concatenate([laminas,q['corteza']])
        eo,i,t,n=buscar(cam,f)
        ea,k,s,u=buscar(control.reshape(-1,3),f)
        real=ea-(z/(nv-1)/2)-rad
        r=dict(nivel_m=q['data']['niveles'][j]['m'],camara_m=round(eo,6),libre_margen_ojo_12cm_m=round(eo-.12,6),minimo_cilindro_acotado_m=round(real,6),
               contacto_ojo=ficha(muestras[ci[i]]),contacto_actor=ficha(muestras[pi[k//nv]]),
               candidatos_cam=n,candidatos_actor=u,mas_cercano_ojo='lámina' if t<len(laminas)else 'madera',
               mas_cercano_actor='lámina' if s<len(laminas)else 'madera')
        print(j,r,flush=True)
        assert eo>.125 and real>0
        niveles.append(r)
    salida=dict(metodo='Ensayo sin recortar por transparencia, todas las caras a cualquier distancia. Para cada uno de los 21 puntos del eje vertical del personaje se mide la distancia a la superficie. Se descuenta medio intervalo entre muestras y el radio completo para obtener el límite inferior.',
                modelo=modelo,firmas=[p['sha256_poses']for p in a],pasos_totales=len(muestras),camaras_unicas=len(cam),pies_unicos=len(pie),radio=rad,altura=z,muestras_verticales=nv,niveles=niveles)
    if guardar:save(modelo+'/Marcha.json',salida)
if __name__=='__main__':
    arh=next((Path(s)for s in sys.argv[1:]if not s.startswith('-')),None)
    raw=arh.read_bytes()if arh else subprocess.check_output(['node',str(R/'marcha_ojos.mjs')])
    comparar(np.asarray(json.loads(raw)),guardar='--guardar'in sys.argv)
