"""Cotejo del rectángulo de recorte cercano de Three.js en planta, alzado y giro en España 18."""
from visibilidad import *
sys.path.insert(0,str(R))
from geometria_control import triangulos
from collections import Counter
import re
def escena(ruta):
    lotes=[];idx=[];huellas={}
    for n in ('Sur16','Sur17','Sur18','Sur19','Sur24','Casco'):
        f=(ruta if n=='Sur18'else R)/(n+'_ensayo.glb')
        if n=='Casco':f=R.parent/'Geometria/Techos/Casco_2025.glb'
        p,huellas[n]=triangulos(f)
        sel=((p.max(axis=1)>[57.,-62.,73.])&(p.min(axis=1)<[101.,-22.,91.])).all(axis=1)
        lotes.append(p[sel]);idx.extend([n]*int(sel.sum()))
    return np.concatenate(lotes),np.array(idx),huellas
def vista(a,b):
    # ENU local. Dirección de norte a este. La inclinación crece mirando hacia abajo.
    x,y=np.sin(a),np.cos(a)
    c,s=np.cos(b),np.sin(b)
    derecho=np.column_stack([y,-x,np.zeros_like(x)])
    alto=np.column_stack([x*s,y*s,c])
    centro=np.column_stack([x*c,y*c,-s])
    return np.stack([derecho,alto,centro],axis=1)
def sat(v,ancho,alto):
    """Ejes separadores del rectángulo en Z cero y cada triángulo en ejes de cámara."""
    eps=1.e-10
    size=np.array([ancho,alto,0.])
    dentro=np.all((v.min(axis=1)<=size+eps)&(v.max(axis=1)>=-size-eps),axis=1)
    bordes=np.roll(v,-1,axis=1)-v
    def integrar(n):
        proyeccion=np.einsum('ijk,ik->ij',v,n)
        limite=np.abs(n[:,0])*ancho+np.abs(n[:,1])*alto+eps
        dentro[:]&=(proyeccion.min(axis=1)<=limite)&(proyeccion.max(axis=1)>=-limite)
    integrar(np.cross(bordes[:,0],bordes[:,1]))
    for e in bordes.transpose(1,0,2):
        integrar(np.cross(e,[1.,0.,0.]))
        integrar(np.cross(e,[0.,1.,0.]))
    return dentro
def casos_simples():
    f=np.array([[[-1.,0.,-1.],[1.,0.,1.],[0.,1.,0.]],
        [[1.,1.,-.1],[2.,2.,.1],[2.,1.,-.1]],
        [[.8,.1,.1],[.8,-1.,-.1],[1.4,.1,-.1]],
        [[-2.,-3.,0.],[2.,-3.,0.],[0.,5.,0.]],
        [[-.4,.1,.1],[.1,-.4,.1],[.1,.1,-.8]]])
    assert sat(f,.5,.5).tolist()==[True,False,False,True,True]
    m=vista(np.array([0.,np.pi*.5]),np.array([0.,0.]))
    assert np.allclose(m[:,2],[[0.,1.,0.],[1.,0.,0.]])
def trazas(f):
    with gzip.open(f.with_suffix('.gz'),'rt')as g:series=json.load(g)
    lineas=np.array([p[:8]for p in series])
    giros=np.array([p[8:10]if len(p)==10 else p[-5:-3]for p in series])
    return lineas,giros
def lentes(lineas,giros,trias,nombres,recorte,fov,aspectos):
    posiciones=lineas[:,4:7]
    rot=vista(*giros.T)
    semialto=recorte*np.tan(np.deg2rad(fov)*.5)
    centro=posiciones+rot[:,2]*recorte
    a=max(aspectos.values())
    margen=semialto*(a*np.abs(rot[:,0])+np.abs(rot[:,1]))+.000001
    x0=centro-margen;x1=centro+margen
    mn=trias.min(axis=1);mx=trias.max(axis=1)
    index=sh.STRtree(sh.box(mn[:,0],mn[:,1],mx[:,0],mx[:,1]))
    pares=index.query(sh.box(x0[:,0],x0[:,1],x1[:,0],x1[:,1]))
    i,j=pares
    valid=(mn[j,2]<=x1[i,2])&(mx[j,2]>=x0[i,2])
    i=i[valid];j=j[valid]
    v=np.einsum('nix,njx->nij',trias[j]-centro[i,None,:],rot[i])
    resultados={}
    for k,rel in aspectos.items():
        w=sat(v,semialto*rel,semialto)
        norden=np.unique(i[w])
        numero={name:int(len(set(i[w&(nombres[j]==name)])))for name in np.unique(nombres[j[w]])}
        resultados[k]=dict(semiancho_m=r(semialto*rel),instantes=int(len(norden)),por_malla=numero,
            primeros=norden[:8].tolist())
    return dict(lecturas=len(lineas),semialto_m=r(semialto),pares_candidatos=len(i),formatos=resultados)
def cruces(lineas,trias,nombres):
    ids=np.flatnonzero(np.diff(lineas[:,0])==0)
    origen=lineas[ids,4:7];final=lineas[ids+1,4:7]
    h=consulta(origen,final,trias)
    instante=sorted(set(int(ids[i])for i,*_ in h))
    por=Counter(nombres[j]for i,j,*_ in h)
    return dict(intervalos=int(len(ids)),con_corte=len(instante),cortes_por_malla=dict(por),primeros=instante[:8])
def programa():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('trazas',type=Path)
    ap.add_argument('--variante',type=Path,default=R)
    ap.add_argument('--salida',type=Path,default=D/'Recorte.json')
    ap.add_argument('--modos',nargs='+',default=['ensayo','camara','giroA','giroB'])
    ap.add_argument('--solo-planos',action='store_true')
    a=ap.parse_args()
    casos_simples()
    escena_js=P/'PrototipoWeb/escena.js'
    texto=escena_js.read_text()
    m=re.search(r'PerspectiveCamera\(C\.fovVertical,innerWidth/innerHeight,([.\d]+),',texto)
    cerca=float(m.group(1))
    assert "cam.rotation.set(-view.pitch,-view.yaw,0,'YXZ')"in texto
    fov=leer(P/'PrototipoWeb/control.json')['fovVertical']
    v,nombres,huellas=escena(a.variante)
    sal=dict(metodo='Intersección exacta por ejes separadores entre el rectángulo cercano y cada triángulo de edificio en la caja local. Entre dos cuadros consecutivos también se contrasta el segmento recto entre centros de lente. La línea de unión aproxima la transición, sin interpolar el gesto ni el ángulo.',
        recorte_m=cerca,fov_vertical=fov,sha256_escena_js=sha(escena_js),sha256_glb=huellas,
        limites='Se prueban la versión nueva de España 18 y su entorno inmediato en ambas cámaras. Se excluyen otros modelos, la mula, Elvira, vehículos, mobiliario ajeno y suelo.',
        triangulos_filtrados=len(v),modos={})
    formatos={'9x16':9/16,'16x9':16/9,'20x9':20/9,'32x9':32/9}
    for modo in a.modos:
        ruta=a.trazas/modo
        lineas,giros=trazas(ruta)
        assert np.all((lineas[:,4:7]>[57.3,-61.7,73.3])&(lineas[:,4:7]<[100.7,-22.3,90.7]))
        d=lentes(lineas,giros,v,nombres,cerca,fov,formatos)
        d['sha256_traza']=sha(ruta.with_suffix('.json'))
        if not a.solo_planos:d['trayectoria']=cruces(lineas,v,nombres)
        sal['modos'][modo]=d
        print(modo,{k:q['instantes']for k,q in d['formatos'].items()},d.get('trayectoria',{}),flush=True)
    guardar(a.salida,sal)
if __name__=='__main__':programa()
