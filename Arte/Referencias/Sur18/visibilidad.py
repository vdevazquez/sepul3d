"""Comprueba el brazo de cámara y los centros de paso con los GLB. No exige GPU."""
from medir import *
from union import leer_lote
import shapely as sh
import argparse,gzip,json
def edificios(ruta):
    lotes=[];idx=[];huellas={};tags=[]
    for n in (17,18,19):
        f=(ruta if n==18 else R)/f'Sur{n}_ensayo.glb'
        huellas[n]=sha(f)
        for mat,o in leer_lote(f).items():
            p=(o['caras']['POSITION']+o['t'])[:,:,[0,2,1]]*[1,-1,1]
            lotes.append(p);idx.extend([n]*len(p))
            tags.extend([mat]*len(p))
    return np.concatenate(lotes),np.array(idx),np.array(tags),huellas
def componente(n,mat,c):
    p=uv(c);h=c[:,2]
    def cota(*q):return np.any(np.abs(h[:,None]-np.array(q)[None,:])<.00003)
    if n==18 and mat=='Madera':
        if cota(81.368,81.661):return '18 · forjado'
        if cota(81.132,81.422):return '18 · dintel exterior'
        if cota(81.319,81.371):return '18 · entablado'
        if cota(81.059898,81.351):return '18 · vigueta'
    if n==19 and mat=='Madera':
        if cota(81.411,81.617):return '19 · forjado'
        if cota(81.243,81.483):return '19 · dintel exterior'
        if cota(81.485,81.657):return '19 · balcón'
        if cota(81.388,81.523):return '19 · vigueta'
    if n in (18,19)and mat=='Piedra'and h.max()<=81.32:
        soportes=ejes[:2]if n==18 else np.array([uv(o['puntos']).mean(axis=0)for o in leer(R/'mobiliario_sur19.json')[:3]])
        if np.max(abs(p[:,None,:]-soportes[None,:,:]),axis=(0,2)).min()<.31:
            return f'{n} · pilar'
    return f'{n} · {mat}'
def desglose(hit,trias,ids,tags,lineas,registros):
    primeros={};tipos={};espesor={};trayectos={}
    for i,j,pos,t in hit:
        if j not in tipos:tipos[j]=componente(ids[j],tags[j],trias[j])
        if i not in primeros or t<primeros[i][0]:primeros[i]=[t,tipos[j],pos]
    for i,(t,n,p)in primeros.items():
        espesor.setdefault(n,[]).append(np.linalg.norm(lineas[i,4:7]-p))
        paso=registros[int(lineas[i,0])]
        clave=paso['nombre']+(' · vuelta'if paso['vuelta']else ' · ida')
        trayectos[clave]=trayectos.get(clave,0)+1
    largo={k:dict(**resumen(v),mas_de_52mm=int((np.array(v)>.052).sum()))for k,v in espesor.items()}
    return dict(por_primera_cara_y_distancia_a_lente_m=largo,por_sentido=trayectos)
def consulta(o,d,p):
    mn=p.min(axis=1);mx=p.max(axis=1)
    index=sh.STRtree(sh.box(mn[:,0],mn[:,1],mx[:,0],mx[:,1]))
    a=p[:,0];s=p[:,1]-a;t=p[:,2]-a
    impactos=[]
    escalar=lambda u,v:np.einsum('ij,ij->i',u,v)
    for h in range(0,len(o),112):
        x=o[h:h+112];y=d[h:h+112];rayo=y-x
        sel=np.linalg.norm(rayo,axis=1)>1.e-5
        if not np.any(sel):continue
        filas,caras=index.query(sh.linestrings(np.stack([x[:,:2],y[:,:2]],axis=1)))
        valid=sel[filas]&(mn[caras,2]<=np.maximum(x[filas,2],y[filas,2]))&(mx[caras,2]>=np.minimum(x[filas,2],y[filas,2]))
        i,j=filas[valid],caras[valid]
        if len(i)==0:continue
        eje=np.cross(rayo[i],t[j]);q=x[i]-a[j];eje2=np.cross(q,s[j])
        det=escalar(s[j],eje)
        ok=np.abs(det)>1.e-11
        det=np.where(ok,det,1.)
        u=escalar(q,eje)/det;v=escalar(rayo[i],eje2)/det
        coef=escalar(t[j],eje2)/det
        dentro=ok&(coef>1e-5)&(coef<.99999)&(u>=-1.e-9)&(v>=-1.e-9)&(u+v<=1.000000001)
        for it in np.flatnonzero(dentro):
            k=i[it];pos=x[k]+coef[it]*rayo[k]
            impactos.append((int(k+h),int(j[it]),res(pos),r(coef[it])))
    return impactos
def comprobar(origen,archivos):
    quita=lambda n:origen.with_suffix('.'+n)
    doc=leer(quita('json'))
    with gzip.open(quita('gz'),'rt')as f:series=json.load(f)
    lineas=np.array([p[:8]for p in series])
    pasos=lineas[:,1:4].copy()
    cabeza=pasos.copy();cabeza[:,2]+=lineas[:,7]
    lente=lineas[:,4:7]
    assert len(pasos)==doc['lecturas']
    mask=np.linalg.norm(lente-cabeza,axis=1)>.00001
    trias,ids,tags,hashes=edificios(archivos)
    zmin=np.min(pasos[:,2]);zmax=max(np.max(lente[:,2]),np.max(pasos[:,2])+1.84)
    k=(trias[:,:,2].min(axis=1)<=zmax)&(trias[:,:,2].max(axis=1)>=zmin)
    trias=trias[k];ids=ids[k];tags=tags[k]
    hit=consulta(cabeza,lente,trias)
    cruz=consulta(pasos+[0,0,.001],pasos+[0,0,1.84],trias)
    def resumen_hits(m):
        return dict(n=len({i for i,*_ in m}),ejemplos=[dict(fila=i,registro=int(lineas[i,0]),glb=int(ids[j]),
            posicion=pos,fraccion=r)for i,j,pos,r in m[:4]])
    return dict(pasadas=doc['pasadas'],lecturas=len(lineas),sin_meta_o_con_roce=doc['errores'],rayos=int(mask.sum()),
        obstrucciones=resumen_hits(hit),diagnostico=desglose(hit,trias,ids,tags,lineas,doc['registros']),
        centros_interceptados=resumen_hits(cruz),sha256=hashes,
        ensayos=sha(quita('json')),minimo_sobre_suelo=doc['min_ojo_m'],mayor_incremento_por_cuadro=doc['max_incremento_m'])
def generar():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('trazas',type=Path)
    a.add_argument('variante',type=Path)
    a.add_argument('--base',type=Path,default=R)
    a.add_argument('--salida',type=Path,default=D/'Visibilidad.json')
    a.add_argument('--camara',action='store_true')
    args=a.parse_args()
    o=dict(metodo='Intersección de los segmentos de apoyo a lente, y del eje de pie a 1,84 m, con los triángulos de España 17, 18 y 19. Se excluyen otros modelos, personajes, decoración y suelo.')
    variantes=[('ensayo',args.variante),('anterior',args.base)]
    if args.camara:variantes+=[('camara',args.variante),('camaraBase',args.base)]
    for modo,ruta in variantes:
        o[modo]=comprobar(args.trazas/modo,ruta)
        print(modo,o[modo]['obstrucciones'],o[modo]['centros_interceptados'],flush=True)
    guardar(args.salida,o)
if __name__=='__main__':generar()
