"""Cruce triángulo a triángulo con el terreno REAL del montaje a resolución máxima.
Los extremos de la diferencia entre dos planos se dan en vértices del cruce.
La prueba incluye intersecciones arista/arista y cualquier triángulo interior.
"""
from red import *
import shapely as sh
import decodificar
def preparar_terreno(d):
    info=leer(d/'Lienzo.json')
    def tabla(n):
        k='Lienzo_'+n+'.bin'
        assert sha(d/k)==info['archivos'][k]
        return np.memmap(d/k,mode='r',dtype='<f4' if 'XYZ'in n else '<i4').reshape(-1,3)
    v=tabla('XYZ');t=tabla('Triangulos')
    h=tabla('FisicaXYZ');m=tabla('FisicaTri')
    # Los recortes de presentación están bajo los edificios reservados.
    # Si hay una celda incompleta el área lo detectará.
    f=v[t]
    centro=f[:,:,:2].mean(1)
    radio=np.linalg.norm(f[:,:,:2]-centro[:,None],axis=2).max(1)
    normal=radio<3.6
    ids=np.flatnonzero(normal)
    k=cKDTree(centro[ids])
    otros=np.flatnonzero(~normal)
    cq=centro[otros];rad2=radio[otros]
    print('Terreno',len(f),len(otros),round(float(radio.max()),3),flush=True)
    def obtener(p):
        c=np.array(p.centroid.coords[0])
        r=np.linalg.norm(np.asarray(p.exterior.coords)-c,axis=1).max()+.002
        cerca=ids[np.asarray(k.query_ball_point(c,r+3.61),dtype=int)]
        extra=otros[(np.linalg.norm(cq-c,axis=1)<=r+rad2+.004)]
        return f[np.r_[cerca,extra]].astype(float)
    return obtener
def planos_tri(f):
    A=np.empty(f.shape,dtype=float);A[:,:,:2]=f[:,:,:2];A[:,:,2]=1.
    return np.linalg.solve(A,f[:,:,2,None])[:,:,0]
def verificar_contacto(p,roof,suelo):
    pr=sh.polygons(roof[:,:,:2]);pt=sh.polygons(suelo[:,:,:2])
    s=sh.STRtree(pt)
    r,t=s.query(pr,predicate='intersects')
    regiones=sh.intersection(pr[r],pt[t])
    area=sh.area(regiones).sum()
    pts,idx=sh.get_coordinates(regiones,return_index=True)
    a=planos_tri(roof)
    b=planos_tri(suelo)
    techo=np.einsum('ij,ij->i',matriz(pts),a[r[idx]])
    cota=np.einsum('ij,ij->i',matriz(pts),b[t[idx]])
    d=techo-cota
    j=np.argmin(d)
    return dict(pares=len(r),testigos=len(idx),area_m2=round(float(area),5),desvio_planta_m2=round(float(area-p.area),7),
        z_min=round(float(cota.min()),4),z_max=round(float(cota.max()),4),separacion_m=round(float(d[j]),5),
        lugar=[round(float(t),5)for t in [*pts[j],cota[j],techo[j]]])
def participantes(origen,letras='BDEF'):
    total={};estado={};auditoria={}
    for letra in letras:
        fb=letra=='B'
        fs='Pliegues' if fb else 'Mallas'
        rep='Refinadas' if fb else 'Registro'
        path=origen/letra
        for e in leer(path/(fs+'.json')):
            i=e['parte']
            total[i]=e;estado[i]=letra
        for r in leer(path/(rep+'.json')):auditoria[r['parte']]=r
    return total,estado,auditoria
def analizar(origen,destino,d,letras='BDEF'):
    destino.mkdir(exist_ok=True,parents=True)
    terreno=preparar_terreno(d)
    total,estado,audit=participantes(origen,letras)
    print('Modelo',len(total),Counter(estado.values()),flush=True)
    out={}
    for i,e in total.items():
        p=huella(i)
        v=np.asarray(e['xyz']);t=np.asarray(e['caras'])
        info=verificar_contacto(p,v[t],terreno(p))
        out[i]=dict(parte=i,grupo=estado[i],**info)
        if abs(info['desvio_planta_m2'])>.000028*p.length or info['separacion_m']<.34:print('Revisar',out[i])
    escribir(destino/'Contacto.json',out)
    print('Testigos',sum(x['testigos']for x in out.values()),'pares',sum(x['pares']for x in out.values()),'estadística',stats([x['separacion_m']for x in out.values()]),'mínimo',min(x['separacion_m']for x in out.values()))
if __name__=='__main__':analizar(*map(Path,sys.argv[1:4]),*sys.argv[4:5])
