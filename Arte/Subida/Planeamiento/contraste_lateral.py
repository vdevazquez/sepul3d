"""Contraste de la evidencia de los dos niveles junto al pórtico.
La existencia de una cadena de muestras no equivale a paso transitable.
"""
import sys
from datos_subida import *
sys.path.insert(0,str(P))
import medir_lateral as lat
import shapely as sg
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from xml.etree import ElementTree as ET
import zipfile

def direccion(archivo):
    # Lectura local de la dirección exterior. El resultado solo incluye punto, vía y número.
    assert sha(archivo)=='a0615b0bab1b7bf13f0005cf245edb81f8a7b4b19151e10681863621ec9c1812'
    with zipfile.ZipFile(archivo) as z:
        a=ET.fromstring(z.read(next(u for u in z.namelist()if u.endswith('.gml'))))
    cod=lambda el: next(v.split('.')for k,v in el.attrib.items()if k.endswith('}id'))
    nom={cod(el)[-1]:el.find('.//{*}text').text.strip()for el in a.iterfind('.//{*}ThoroughfareName')}
    out=[]
    for el in a.iterfind('.//{*}Address'):
        via,num,_=cod(el)[-3:]
        if nom[via]=='CL VICTORIANO DE LA SERNA' and num=='22':
            q=np.fromstring(el.find('.//{*}pos').text,sep=' ')-[437250,4572050]
            out.append(dict(via=nom[via],numero=num,XY_m=q.round(4)))
    assert len(out)==1
    guardar('Direccion_22.json',dict(zip_sha256=sha(archivo),edicion='2026-08-21',portal=out[0],
        fuente='https://www.catastro.hacienda.gob.es/INSPIRE/Addresses/40/40227-SEPULVEDA/A.ES.SDGC.AD.40227.zip',
        credito='Dirección General del Catastro, 40227, edición INSPIRE AD. Producto derivado sin carácter oficial.'))

def unir(n,ij):
    if len(ij):
        grafo=coo_matrix((np.ones(len(ij),int),ij.T),shape=(n,n)).tocsr()
        return connected_components(grafo,directed=False)[1]
    return np.arange(n)

def prueba(v,ss,ee,sub,radio,permiso=0.):
    """Prueba de continuidad estadística y controles por cada nivel."""
    sel=(v[:,3]==2)&(ss>=18.5)&(ss<=34.)&(ee>=.82)&(ee<=11.7)&(v[:,2]>103)&(v[:,2]<109.5)
    cerca=sg.distance(sg.points(v[:,:2]),sg.LineString([lat.B,lat.C,lat.C+8*lat.CD]))<=radio
    muros=sg.union_all([sg.Polygon(lat.G[i][1][0]) for i in [353,354,494,495]])
    muros=muros.buffer(permiso)
    sel &= cerca & ~sg.contains_xy(muros,v[:,0],v[:,1])
    ids=np.flatnonzero(sel)
    p=v[sel,:3]
    abscisa=ss[sel]
    tramo=lat.frame(p[:,:2],lat.C,lat.CD)
    bajo=sub['calle_baja'][sel]& (tramo[:,0]>=.45) & (tramo[:,0]<=7.8)&(abs(tramo[:,1])<=1.)
    alto=sub['camino_superior'][sel]
    origen=alto&(abscisa>=25)&(abscisa<=27)
    destino=bajo&(tramo[:,0]>=5.8)
    ctrl1=alto&(abscisa>23.75)&(abscisa<24.45)
    ctrl2=bajo&(tramo[:,0]<=2.)
    assert all(m.any()for m in [origen,destino,ctrl1,ctrl2])
    pares=cKDTree(p[:,:2]).query_pairs(5.,output_type='ndarray')
    pares=pares[~sg.intersects(sg.linestrings(p[pares,:2]),muros)]
    delta=np.abs(p[pares[:,1]]-p[pares[:,0]])
    dxy=np.linalg.norm(delta[:,:2],axis=1)
    dz=delta[:,2]
    grade=dz/np.maximum(dxy,1.e-9)
    def prueba_conexion(k):
        etiquetas=unir(len(p),pares[k])
        linked=lambda a,b:bool(np.intersect1d(etiquetas[a],etiquetas[b]).size)
        return dict(n_aristas=int(k.sum()),entre_niveles=linked(origen,destino),
            control_este_superior=linked(origen,ctrl1),
            control_lateral_inferior=linked(ctrl2,destino))
    out=dict(radio_corredor_m=radio,separacion_huellas_m=permiso,n=len(p),
        origen=ids[origen],destino=ids[destino],pruebas=[])
    for dist,g in [(.75,.95),(1.10,.95),(1.5,.95),(1.10,1.25),(1.10,2.),(1.10,4.),(2.,2.)]:
        q=prueba_conexion((dxy<=dist)&(grade<=g))
        out['pruebas'].append(dict(distancia_m=dist,pendiente=g,**q))
    def umbral(r,condicion,escala):
        ok=np.flatnonzero(condicion)
        ix=ok[np.argsort(r[ok])]
        if not prueba_conexion(ix)['entre_niveles']:return None
        a,b=1,len(ix)
        while a<b:
            m=(a+b)//2
            if prueba_conexion(ix[:m])['entre_niveles']: b=m
            else:a=m+1
        e=ix[a-1]
        return dict(valor=round(r[e],5),unidad=escala,indices_del_enlace=ids[pares[e]],
            distancia_m=round(dxy[e],6),desnivel_m=round(dz[e],6),pendiente=round(grade[e],6))
    out['distancia_minima_admitida_a_pendiente_095']=umbral(dxy,grade<=.95,'m')
    out['pendiente_minima_admitida_a_distancia_110']=umbral(grade,dxy<=1.1,'m/m')
    return out

def control():
    data=leer(P/'observaciones_lateral.json')
    assert data['archivo_sha256']==leer(R/'Procedencia.json')['suelo']['sha256']
    v=np.array(data['datos'])
    ss,ee=lat.se(v[:,:2]).T
    masks=lat.clasificar(v)
    out=dict(archivo='../observaciones_lateral.json',sha256=sha(P/'observaciones_lateral.json'),
        aviso='Ensayo de cobertura. Ninguna arista de este grafo se incorpora al juego ni acredita un camino.',
        pruebas=[prueba(v,ss,ee,masks,radio,margen)for radio in [1.50,2.50,3.50]for margen in [0.,.275]])
    g=leer(R/'Direccion_22.json')
    pt=np.array(g['portal']['XY_m'])
    st=lat.frame(pt[None,:],lat.C,lat.CD)[0]
    a,b=lat.G[354][1][0][1:3]
    centro=lat.C+7.25*lat.CD
    v0,v1=lat.frame(v[:,:2],lat.C,lat.CD).T
    k=(v0>=st[0]-1.5)&(v0<=st[0]+1.5)&(v1>=-1.9)&(v1<-.95)
    out['portal']=dict(xy_local_m=pt,desde_giro_y_lateral_m=st.round(6),
           distancia_al_frente_0354_m=round(sg.LineString([a,b]).distance(sg.Point(pt)),6),
           distancia_al_punto_R_m=round(np.linalg.norm(centro-pt),6),
           region_de_3_por_095_m_proxima_al_portal=dict(
             clases=lat.hist(v[k,3]),indices=np.flatnonzero(k)))
    guardar('Giro_lateral.json',out)
    print('Portal',out['portal'])
    for p in out['pruebas']:
        print('Radio y margen',p['radio_corredor_m'],p['separacion_huellas_m'],'n',p['n'],p['pruebas'][1],
           p['distancia_minima_admitida_a_pendiente_095'],p['pendiente_minima_admitida_a_distancia_110'])

if __name__=='__main__':
    if len(sys.argv)>1:
        direccion(sys.argv[1])
    control()
