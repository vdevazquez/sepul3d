"""Cuantificación y controles para la ampliación de la visita.
La malla de una parte conserva todos los vértices del límite de Catastro, patios
y aristas compartidas. Las coordenadas de la huella no se deducen de la imagen.
"""
import math,json,sys,struct,csv,zstandard as zstd
from shapely import distance,points
from pathlib import Path
from relieve import evaluar
from superficie import separacion,soporte
from datos import *
from collections import Counter
import metodo_cubiertas as techos
import base64
def guardar(s,p):
    data=zstd.ZstdCompressor(level=18).compress(s)
    assert zstd.ZstdDecompressor().decompress(data)==s
    p.write_bytes(data)
    return dict(archivo=p.name,bytes=len(s),zstd=len(data),sha256=sha(p),sha256_original=hashlib.sha256(s).hexdigest())
def admision(row,err,pts,pol,ok):
    def f(k):return float(row[k] or 1e5)
    if sum(ok)<max(5,len(err)*.75):return 'muestra con apoyo escasa'
    if f('p95_malla_m')>.32 or f('max_malla_m')>.85:return 'residuo de cubierta'
    # Cálculo de la discrepancia bruto y por clase geométrica. Un punto bajo
    # puede pertenecer al paño vertical o a un nivel distinto. Si no está
    # pegado al borde de la huella se aplaza la cubierta completa.
    graves=np.abs(err)>1.4
    if np.mean(graves)>.115:return 'bastantes retornos discrepantes'
    if np.any(graves):
        bordes=distance(points(pts[graves,:2]),pol.boundary)
        if (bordes>.48).any():return 'otra cota interior pendiente'
        if (err[graves]>2.5).any():return 'otra cota alta pendiente'
    return 'incorporar'
def empaquetar(src,cotas,muestras,dst):
    filas={int(a['parte']):a for a in csv.DictReader((src/'Control.csv').open(encoding='utf-8-sig'),delimiter=';')}
    partes_nuevas=leer(src/'Mallas.json')
    grilla=np.load(cotas/'Cotas.npy')*.01
    obtener=construir(leer_muestras(muestras))
    datos=[];resultados=[];ids=[];area=0
    ref=[];nue=[];completo=[];no_seleccion=[];ref_completo=[]
    estadistica=[]
    for q in partes_nuevas:
        i=q['parte'];p=huella(i);u=filas[i]
        v,t,l=(np.asarray(q[k]) for k in ('xyz','caras','borde'))
        # Los vértices proceden de centros de segmentos subdivididos por
        # mitades a partir de centímetros catastrales. Se recupera la fracción
        # binaria exacta y se confronta con una nueva triangulación.
        ref_xy,ref_t,ref_l=techos.triangulate(p,1.71)
        assert np.array_equal(ref_t,t) and np.array_equal(ref_l,l)
        assert np.max(abs(ref_xy-v[:,:2]))<.0000051
        v[:,:2]=ref_xy
        pts,col,pasada=obtener(p)
        aj,_,pr=separacion(i,pts)
        muestra=pts[pr]
        ok=soporte(pts[aj],muestra)
        z=v[:,2]
        XY=v[:,:2]
        v[:,2]=np.round(z,2)
        assert np.isfinite(v).all() and (v[:,2]>-320).all()
        pts2=v[t,:2]
        S=np.linalg.det(pts2[:,1:]-pts2[:,0:1])*.5
        assert np.min(S)>0 and abs(S.sum()-p.area)<.00001
        err=techos.validation(v,t,muestra)
        # Diferencia con signo, sin descartar los retornos bajos de paredes o aleros.
        levantada=muestra.copy();levantada[:,2]+=300
        diferencia=techos.validation(v,t,levantada)-300
        assert np.max(abs(abs(diferencia)-err))<1e-7
        original=abs(muestra[:,2]-alturas[i][1])
        decision=admision(u,diferencia,muestra,p,ok)
        zterreno=evaluar(grilla,XY)
        interior=np.max(abs(XY),axis=1)<=152.5
        zterreno[interior]=altura(XY[interior])
        if decision=='incorporar' and np.min(v[:,2]-zterreno)<.50:decision='intersección con el terreno'
        resultados.append([i,decision,len(muestra),int(sum(ok)),round(float(np.max(err)),4),round(float(np.median(err[ok])),4) if np.any(ok) else '',round(float(np.min(v[:,2]-zterreno)),4)])
        if decision!='incorporar':no_seleccion.append(i);continue
        piso=min(q['piso'],zterreno.min()-1)
        piso=np.floor(piso*100)*.01
        datos.append((i,v,t,l,piso,q['color']));ids.append(i);area+=p.area
        ref.extend(original[ok]);nue.extend(err[ok]);completo.extend(err);ref_completo.extend(original)
        # Número de subdivisiones binarias en el borde, tras cada punto original.
        remate=float(np.max(v[:,2]))
        estadistica.append((i,int(round(remate*100))))
    # La conectividad se publica. No se repite la triangulación en el navegador.
    entradas=[];posiciones=[];zgt=[];indices=[];entrada_2=[]
    for i,v,t,l,piso,rgb in datos:
        assert len(v)<65535 and len(t)<65535
        # Unidades de 1/256 de centímetro relativas al primer vértice, que ya tiene dos decimales.
        # La geometría matemática sigue en Mallas.json y se comprueba la cuantificación.
        zgt.append(np.rint(v[:,2]*100).astype('<i2'))
        xy=np.rint(v[:,:2]*25600).astype(np.int32)
        assert np.max(abs(xy/25600-v[:,:2]))<1e-8, (i,np.max(abs(xy/25600-v[:,:2])))
        posiciones.append(np.diff(xy,axis=0,prepend=xy[:1]))
        tri=np.vstack((t,np.c_[l,-np.ones(len(l),dtype=int)]))
        indices.append(tri)
        entradas.append(struct.pack('<HHHHiihhBBB',i,len(v),len(t),len(l),int(xy[0,0]),int(xy[0,1]),int(round(piso*100)),int(np.median(zgt[-1])),*rgb))
        entrada_2.append(zgt[-1]-int(np.median(zgt[-1])))
    cabecera=struct.pack('<HHII',2,len(datos),sum(map(len,zgt)),sum(map(len,indices)))
    flujo=bytearray(cabecera+b''.join(entradas))
    def columnas(q):
        return np.ascontiguousarray(q).view(np.uint8).reshape((len(q),-1)).T.copy().tobytes()
    flujo+=columnas(np.vstack(posiciones).astype('<i4'))
    flujo+=columnas(np.concatenate(entrada_2).astype('<i2'))
    flujo+=columnas(np.vstack(indices).astype('<u2'))
    modelo=guardar(bytes(flujo),dst/'Cubiertas.bin')
    with (dst/'Partes.csv').open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.writer(f,delimiter=';')
        w.writerow('parte decision reserva apoyo max_todos_m mediana_apoyo_m altura_minima_sobre_terreno_m'.split());w.writerows(resultados)
    (dst/'Claves.json').write_text(json.dumps(ids)+'\n',encoding='utf-8')
    informe=dict(mallas=sha(src/'Mallas.json'),origen=sha(muestras),suelo=sha(cotas/'Cotas.npy'),modelo=modelo,
       estados=Counter(q[1] for q in resultados),partes=len(datos),superficie_m2=round(area,3),vertices_cubierta=sum(len(q[1]) for q in datos),
       triangulos_cubierta=sum(len(q[2]) for q in datos),aristas_limite=sum(len(q[3]) for q in datos),
       discrepancia_bruta_anterior=stats(ref_completo),discrepancia_bruta_nueva=stats(completo),con_apoyo_anterior=stats(ref),con_apoyo_nueva=stats(nue),
       nota='La reserva también intervino en la elección de las piezas. Se publican las diferencias con los ecos compatibles con cubierta y con todos los ecos interiores, incluidas las lecturas bajas junto al borde.')
    escribir(dst/'Cobertura.json',informe)
    print(json.dumps(informe,ensure_ascii=False,indent=2))
    return datos
def cotas(c,d):
    g=np.load(c/'Cotas.npy')
    delta=np.diff(np.diff(g.astype(np.int32),axis=1,prepend=0),axis=0,prepend=0)
    assert np.abs(delta).max()<32768
    buffer=delta.astype('<i2').view(np.uint8).reshape(-1,2).T.copy().tobytes()
    info=guardar(buffer,d/'Terreno.bin')
    info.update(cotas_npy=sha(c/'Cotas.npy'),lado=g.shape[0],paso_m=1.25,sha256_cm=hashlib.sha256(g.astype('<i2').tobytes()).hexdigest())
    escribir(d/'Terreno.json',info)
    print(info,flush=True)
def agrupar(destino):
    # Un solo recurso para Node y los dos HTML, sin peticiones a la red.
    j={n:base64.b64encode((destino/(n+'.bin')).read_bytes()).decode('ascii') for n in ('Terreno','Cubiertas')}
    (destino/'Capas.json').write_text(json.dumps(j,separators=(',',':'))+'\n',encoding='utf-8')
if __name__=='__main__':
    origen,regular,nube,destino=map(Path,sys.argv[1:5]);destino.mkdir(parents=True,exist_ok=True)
    cotas(regular,destino)
    empaquetar(origen,regular,nube,destino)
    agrupar(destino)
