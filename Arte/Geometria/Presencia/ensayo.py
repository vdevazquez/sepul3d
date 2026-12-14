"""Visibilidad estimada de los paños en las primeras calles, sin aplicación interactiva.
Genera las tablas con el mismo conjunto estático de modelos registrado en control_glb.
Requiere Python, NumPy, Shapely y compilador C++17. El núcleo temporal se elimina al terminar.
"""
from pathlib import Path
import csv, ctypes, hashlib, json, math, struct, subprocess, tempfile
from collections import defaultdict, Counter
import numpy as np
from shapely import Polygon, LineString, constrained_delaunay_triangles
base=Path(__file__).resolve().parent
geom=base.parent
arte=geom.parent
proyecto=arte.parent
nube=arte/'Nube'
fuente=proyecto/'BaseOriginal'/'Base_Sepulveda'
version='AA' if (proyecto/'Pruebas/Web/Lectura/AA/tomas.json').is_file() else 'V'
opticas=proyecto/'Pruebas'/'Web'/'Lectura'/version/'tomas.json'
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def guardar(p,a):Path(p).write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def leer_tabla(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f,delimiter=';'))
def tabla(p,campos,filas):
    with p.open('w',encoding='utf-8-sig',newline='')as f:
        writer=csv.writer(f,delimiter=';')
        writer.writerow(campos.split('|'));writer.writerows(filas)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
control=leer(geom/'control_glb.json')
partes=leer(fuente/'Volumenes_Catastro.json')
alturas=leer(geom/'volumenes.json')
import sys
sys.path.insert(0,str(geom))
from recortes import apoyos_vigentes
apoyos=apoyos_vigentes()
casco=leer(geom/'Techos'/'partes.json')
ocultar=set(casco+control['Casco']['ids_con_sustitucion_singular'])
tramos=leer_tabla(geom/'Tramos_DGC.csv')
frentes={r['id']:r for r in leer_tabla(geom/'Frentes.csv')}
tomas={r['id']:r for r in leer_tabla(geom/'Tomas.csv')}
direccion=defaultdict(list)
for r in leer_tabla(arte/'Referencias'/'Direcciones.csv'):
    v=list(r.values())
    if v[8].startswith('F'):direccion[v[8]].append(v[0]+' '+v[1])
por_parte=defaultdict(list)
segmentos=[];tokens={}
for k,r in enumerate(tramos):
    codigo=r['id'];tokens[codigo]=k
    por_parte[int(r['parte'][6:])].append(k)
    segmentos.append([float(r['local_'+a+str(j)])for j in [0,1]for a in ['X','Y']])
segmentos=np.asarray(segmentos).reshape(-1,2,2)
origen=segmentos[:,0];AB=segmentos[:,1]-origen;norma2=np.sum(AB**2,1)
assert np.all(norma2>0)
# 0 cielo, 1 suelo, 2 tapas, 3 objeto o faldón no asignado, 100000 + índice = pared
# de la extrusión exacta, 200000 + índice = pared Casco, 300000 + índice = estudio.
escala=100000
def asignar(t,partes,conjunto):
    resultado=np.full(len(t),3,dtype=np.int32)
    if not partes:return resultado
    indices=np.asarray([a for n in partes for a in por_parte[n]])
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    jj=np.where(n[:,2]**2<.35*np.sum(n*n,1))[0]
    c=t[jj,:,:2].mean(axis=1)
    # Distancia en planta al segmento más próximo de las partes de ese lote.
    # En Casco solo se acepta coincidencia en planta al centímetro.
    # En los alzados, .60 m para incluir zócalos y carpintería saliente.
    # Los dos vuelos estimados de Soportales se referencian al frente desplazado.
    best=np.full(len(c),.01**2 if conjunto else .60**2)
    clase=2 if conjunto else 3
    for a in indices:
        r=tramos[a]
        if not conjunto and r['clasificacion']!='candidato':continue
        orig=origen[a].copy()
        if r['id'] in ['F0832-00-004','F0831-00-003']:
            az=math.radians(float(r['azimut_exterior_grados']))
            orig+=np.array((math.sin(az),math.cos(az)))*2.38
        u=c[:,0]-orig[0];v=c[:,1]-orig[1]
        l=np.clip((u*AB[a,0]+v*AB[a,1])/norma2[a],0,1)
        d2=(u-l*AB[a,0])**2+(v-l*AB[a,1])**2
        ok=d2<best;best[ok]=d2[ok];resultado[jj[ok]]=clase*escala+a
    return resultado
def lote(path,partes,conjunto):
    b=path.read_bytes()
    assert b[:4]==b'glTF' and struct.unpack_from('<I',b,4)[0]==2
    fin=20+struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:fin]);cuerpo=fin+8
    def obtener(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        assert 'byteStride'not in v and 'sparse'not in a
        tipo={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        n={'SCALAR':1,'VEC3':3}[a['type']]
        offset=cuerpo+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(b,dtype=tipo,count=a['count']*n,offset=offset).reshape(-1,n)
    for nodo in doc['nodes']:
        assert set(nodo)<=dict.fromkeys(['name','translation','mesh','extras']).keys()
        ids=partes if not conjunto else nodo['extras']['candidatas']
        for p in doc['meshes'][nodo['mesh']]['primitives']:
            assert p.get('mode',4)==4
            q=np.float64(obtener(p['attributes']['POSITION']))+nodo.get('translation',[0,0,0])
            caras=obtener(p['indices']).reshape(-1,3)
            t=(q[:,[0,2,1]]*[1,-1,1])[caras]
            yield t,asignar(t,ids,conjunto)
def lotes():
    for nom,d in control.items():
        conjunto=nom=='Casco'
        if conjunto:
            path=geom/'Techos'/'Casco_2025.glb';ids=casco
        else:
            candidatos=list(arte.glob('*/'+nom+'_ensayo.glb'))
            assert len(candidatos)==1
            path=candidatos[0]
            m=leer(path.with_suffix('.json'))
            ids={'Azogue':[591],'Carcel':[539,541,542],'Terraza':[],'Cierre':[]}.get(nom,m.get('sustituye_visual',[])+m.get('sobre_parte',[]))
        assert sha(path)==d['sha256_glb'],nom+' ha cambiado respecto al control de Blender'
        total=0
        for t,k in lote(path,ids,conjunto):
            total+=len(t)
            yield t,k
        assert total==d['triangulos']
def originales():
    piezas=[];etiquetas=[]
    for i,(_,anillos) in enumerate(partes):
        if i in ocultar:continue
        z0,z1=alturas[i];z0=min(z0,apoyos.get(str(i),z0))
        for a in por_parte[i]:
            (x,y),(X,Y)=segmentos[a]
            piezas.extend([[(x,y,z0),(X,Y,z0),(x,y,z1)],[(X,Y,z0),(X,Y,z1),(x,y,z1)]])
            etiquetas.extend([escala+a,escala+a])
        p=Polygon(anillos[0],anillos[1:])
        for t in constrained_delaunay_triangles(p).geoms:
            for z in [z0,z1]:
                piezas.append([(*q,z) for q in list(t.exterior.coords)[:3]])
                etiquetas.append(2)
    yield np.asarray(piezas),np.int32(etiquetas)
def superficie():
    import sys
    sys.path.insert(0,str(geom))
    from recortes import sources
    z=np.asarray(leer(nube/'suelo2025.json'))
    assert z.shape==(611,611)
    y,x=np.indices(z.shape);v=np.stack((x*.5-152.5,152.5-y*.5,z),axis=-1)
    m=np.ones((610,610,2),dtype=bool)
    def agregar(t):return t,np.ones(len(t),dtype=np.int32)
    for src in sources:
        d=leer(src)
        for i,j in d['celdas']:m[i,j,:]=False
        yield agregar(np.asarray(d['vertices'])[np.int32(d['triangulos'])[:,:3]])
    for n in ['0566','0585']:
        d=leer(nube/('bajo'+n+'.json'))
        m.ravel()[d['indices']]=False
        for c in d['cortes']:
            m.ravel()[c['indice']]=False
            yield agregar(np.asarray(c['triangulos']))
    for lado,gr in enumerate([(v[:-1,:-1],v[1:,:-1],v[:-1,1:]),(v[1:,:-1],v[1:,1:],v[:-1,1:])]):
        yield agregar(np.stack([g[m[:,:,lado]]for g in gr],axis=1))
class Escena:
    def __init__(self,src):
        bloques=list(originales())+list(lotes())+list(superficie())
        self.t=np.ascontiguousarray(np.concatenate([t for t,k in bloques]),dtype=np.float64)
        self.k=np.ascontiguousarray(np.concatenate([k for t,k in bloques]),dtype=np.int32)
        assert self.t.shape==(len(self.k),3,3) and np.isfinite(self.t).all()
        self.comp=src.evaluar
        I=ctypes.c_int;P=ctypes.c_void_p;D=ctypes.c_double
        self.comp.restype=None;self.comp.argtypes=[I,P,P,I,I,P,D,D,D,P,P]
    def ver(self,origen,rumbo,elevacion,w,h,fov,lejos):
        a,b=rumbo,elevacion
        cam=np.array([origen,[math.cos(a),-math.sin(a),0.],[-math.sin(a)*math.sin(b),-math.cos(a)*math.sin(b),math.cos(b)],
                    [math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)]],dtype=np.float64)
        assert np.allclose(cam[1:]@cam[1:].T,np.eye(3))
        foco=.5*h/math.tan(.5*math.radians(fov))
        id=np.empty((h,w),dtype=np.int32);inv=np.empty_like(id,dtype=np.float64)
        self.comp(len(self.k),self.t.ctypes.data,self.k.ctypes.data,w,h,cam.ctypes.data,foco,.052,lejos,id.ctypes.data,inv.ctypes.data)
        return id,inv,cam,foco
def ver_banco():
    # Autocomprobación. Dos cuadrados a distinta profundidad y uno atravesando el plano cercano.
    def cuadrado(y,a):
        p=[(-a,y,-a),(a,y,-a),(a,y,a),(-a,y,a)]
        return [[p[0],p[1],p[2]],[p[2],p[3],p[0]]]
    retorno=object.__new__(Escena);retorno.comp=mundo.comp
    retorno.t=np.float64(cuadrado(4.,2.)+cuadrado(2.,.5)+[[(-.4,.04,.5),(.4,-1.,-.1),(.2,.8,.2)]])
    retorno.k=np.int32([77,77,88,88,99])
    id,inv,_,_=retorno.ver([0,0,0],0.,0.,160,100,90.,10.)
    assert np.count_nonzero(id==99)>0 and id[50,80]==88 and id[50,60]==77
    assert np.allclose(inv[id==88],.5) and np.allclose(inv[id==77],.25)
    retorno.t[-1,:,1]=-1
    id,inv,_,_=retorno.ver([0,0,0],0.,0.,160,100,90.,10.)
    assert np.count_nonzero(id==88)==24*24 or np.count_nonzero(id==88)==26*26
    assert np.count_nonzero(id==77)+np.count_nonzero(id==88)==2500
    return {str(k):int(np.count_nonzero(id==k))for k in [77,88]}
def muestreo(id):
    k,n=np.unique(id,return_counts=True)
    total=defaultdict(int);por=defaultdict(lambda:[0,0,0])
    for c,m in zip(k,n):
        if c<escala:continue
        s,q=divmod(int(c),escala);key=tramos[q]['id']
        total[key]+=int(m);por[key][s-1]+=int(m)
    return total,por
def camaras():
    for t in leer(opticas)['tomas']:
        x,z,ny=t['camara'];p,h,r,orden=t['direccion']
        assert r==0 and orden=='YXZ'
        yield t['vista'],[x,-ny,z],-h,p
def estaciones():
    ejes={a[-1]:a[2]for a in leer(fuente/'Calles_OSM.json')}
    trigo=LineString(ejes['292739224'])
    linea=LineString(ejes['292739224']+ejes['32451203'][1:])
    puntos=np.float64([[float(t[a])for a in ['s_m','ETRS_E_m','ETRS_N_m','LiDAR_2025_m']]for t in leer_tabla(geom/'Perfiles.csv') if t['trayecto']=='Inicio'])
    for s in sorted(set(list(np.arange(0.,linea.length,2.))+[trigo.length,linea.length])):
        x,y=linea.interpolate(s).coords[0]
        z=np.interp(s,puntos[:,0],puntos[:,3])-900
        for sentido in (1,-1):
            # La mirada sigue el eje los seis metros siguientes. En el extremo
            # la dirección se apoya en el primer o último tramo existente.
            a=abs(s-6)
            q=linea.interpolate(max(0,min(s+6*sentido,linea.length)))
            if math.hypot(q.x-x,q.y-y)<.01:
                p=linea.interpolate(max(0,min(s-6*sentido,linea.length)))
                dx=x-p.x;dy=y-p.y
            else:dx=q.x-x;dy=q.y-y
            yield ('ida'if sentido>0 else'vuelta'),float(s),[x,y,float(z)+1.65],math.atan2(dx,dy),.06
def optica(camara,medida):
    id,inv,mat,foco=medida
    codigo=tokens['F0542-00-030']
    neutro=(id==escala+codigo)|(id==2*escala+codigo)
    lab=id==3*escala+codigo
    i,j=np.where(neutro|lab)
    if len(i)==0:return None
    h,w=id.shape
    dy=inv[i,j]
    xyz=mat[0]+(mat[3]+mat[1]*(j[:,None]+.5-w*.5)/foco+mat[2]*(h*.5-i[:,None]-.5)/foco)/dy[:,None]
    k=tokens['F0542-00-030']
    u=(xyz[:,:2]-origen[k])@AB[k]/np.sqrt(norma2[k])
    d=np.abs(np.sum((xyz[:,:2]-origen[k])*[-AB[k,1],AB[k,0]],axis=1))/np.sqrt(norma2[k])
    # Solo los puntos de extrusión están obligados a coincidir con
    # la huella al micrómetro. Las tablas de detalle incluyen salientes.
    if np.any(neutro):assert np.max(d[neutro[i,j]])<.0101
    filas=[]
    for y in (0,100,300,500,700,780):
        x=j[i==y]
        if len(x):filas.append([int(y),int(np.min(x)),int(np.max(x))])
    return {'muestras':len(i),'porcentaje':round(100.*len(i)/id.size,5),'resolucion':[w,h],
            'muestras_alzados':int(lab.sum()),'muestras_volumen_previo':int(neutro.sum()),
            'porcentaje_alzados':round(100.*lab.sum()/id.size,5),
            'porcentaje_volumen_previo':round(100.*neutro.sum()/id.size,5),
            'abscisa_del_paño_desde_39_53_m':[round(float(np.min(u)),4),round(float(np.max(u)),4)],
            'Z_local_visible_m':[round(float(np.min(xyz[:,2])),4),round(float(np.max(xyz[:,2])),4)],
            'distancia_mínima_m':round(float(np.min(np.linalg.norm(xyz-mat[0],axis=1))),4),
            'intervalo_pantalla_fila_inicio_fin':filas}
def lector(mundo):
    fov=float(leer(proyecto/'PrototipoWeb'/'control.json')['fovVertical'])
    assert fov==56.
    banco=ver_banco()
    suma=defaultdict(list)
    resultados=[];vistas=[];calle={}
    def registrar(nombre,punto,a,b,s,grupo,w=320,h=180):
        m=mundo.ver(punto,a,b,w,h,fov,48.)
        total,por=muestreo(m[0])
        conteo=Counter()
        for k,n in total.items():
            ratio=100*n/(w*h)
            neutros=(por[k][0]+por[k][1])*100/(w*h)
            if ratio<.03:continue
            estado=frentes.get(k,{}).get('estado','fuera del registro')
            clase=tramos[tokens[k]]['clasificacion']
            suma[k].append(dict(vista=nombre,grupo=grupo,s=s,total=ratio,neutro=neutros,conteo=n))
            resultados.append([nombre,grupo,s,k,clase,estado,n,*por[k],round(ratio,5),round(neutros,5)])
            conteo[estado]+=ratio
        vistas.append([nombre,grupo,s,*[round(x,4)for x in punto],round(a,7),round(b,7),w,h,round(conteo['pendiente'],5),round(conteo['aproximado'],5),round(conteo['fuera del registro'],5)])
        if nombre=='Calle':
            for ancho,alto in [(320,180),(720,405),(1440,810)]:
                t=m if ancho==w else mundo.ver(punto,a,b,ancho,alto,fov,48.)
                calle[str(ancho)]=optica(nombre,t)
            assert all(calle.values()) and max(c['porcentaje'] for c in calle.values())-min(c['porcentaje'] for c in calle.values())<.2
    for v,o,a,b in camaras():registrar(v,o,a,b,'','toma web',720,405)
    for k,(sentido,s,o,a,b) in enumerate(estaciones()):
        nombre=('I' if sentido=='ida'else'V')+str(k//2+1).zfill(2)
        registrar(nombre,o,a,b,round(s,5),sentido)
    tabla(base/'Lectura.csv','vista|grupo|abscisa_m|id|clasificacion|estado|pixeles|extrusion|pared_Casco|estudio_proximo|porcentaje_encuadre|porcentaje_extrusion_y_Casco',resultados)
    tabla(base/'Estaciones.csv','vista|grupo|abscisa_m|X|Y|Z|rumbo_rad_desde_norte|elevacion_rad|ancho_px|alto_px|pendiente_pct|aproximado_pct|sin_candidato_pct',vistas)
    filas=[]
    for codigo in sorted(set(tomas)|set(suma)):
        r=tramos[tokens[codigo]]
        estado=frentes.get(codigo,{}).get('estado','fuera del registro')
        cam=[t for t in suma[codigo] if t['grupo']=='toma web']
        ruta=[t for t in suma[codigo] if t['grupo']!='toma web']
        pct=lambda t:t['total']
        mayor=lambda t:max(t,key=pct,default={})
        mejor_cam=mayor(cam);mejor_eje=mayor(ruta)
        mejor=mayor(cam+ruta)
        maximo=mejor.get('total',0)
        x=lambda t:round(t.get('total',0),4)
        pico=max([t['neutro']for t in cam+ruta]+[0])
        primero=sorted(ruta,key=lambda t:t['s'])
        c0=primero[0]['s'] if ruta else ''
        c1=primero[-1]['s'] if ruta else ''
        # Umbral editorial de inspección. No es tolerancia topográfica.
        grupo='sin muestra' if not mejor else ('prioritaria' if estado=='pendiente' and maximo>=1. else 'visible')
        if estado=='fuera del registro' and maximo>=1.:grupo='revisar clasificación'
        filas.append([codigo,r['parte'],r['clasificacion'],estado,grupo,frentes.get(codigo,{}).get('via_candidata',''),', '.join(direccion[codigo]),r['ancho_m'],len(ruta),c0,c1,
                    mejor_eje.get('vista',''),x(mejor_eje),mejor_cam.get('vista',''),x(mejor_cam),round(pico,4),mejor.get('vista',''),x(mejor)])
    filas.sort(key=lambda t:(t[4]!='prioritaria',-t[-1],t[0]))
    tabla(base/'Primer_tramo.csv','id|parte|clasificacion|estado|revision|eje_candidato|portal_proximo_DGC|longitud_m|vistas_en_eje|primera_muestra_m|ultima_muestra_m|mejor_eje|max_eje_pct|toma_web|max_web_pct|max_pared_neutra_pct|mejor_vista|max_pct',filas)
    z=[f for f in filas if f[4]=='prioritaria']
    def contar(marca):
        d=Counter()
        for row in filas:
            q=suma[row[0]]
            if any(marca(i) for i in q):d[row[3]]+=1
        return d
    resumen={
      'alcance':'Primeros 57,303 m de la ruta blanca, Plaza del Trigo y Plaza de España. También se ensayan las poses procedentes de Lectura/'+version+'.',
      'tomas':str(opticas.relative_to(proyecto)),
      'orientacion':'Locales E, N, cota menos 900 m. Óptica 56 grados de campo vertical, 16 por 9. Plano cercano 0,052 m y profundidad axial de 48 m. Dos caras, sin transparencia.',
      'muestras':'Cada 2 m y extremos de vía. Vista a 1,65 m según Perfiles.csv, mirando a un punto del eje a 6 m, elevación fija 0,06 rad. Se conservan las poses independientes de la web.',
      'metodo':'Se calcula la primera superficie de cada muestra con búfer de profundidad. En las extrusiones se conoce la arista exacta. Para Casco se admite 1 cm en planta. Las piezas de los alzados se atribuyen al segmento más próximo de las partes del mismo estudio si su centro está a 0,60 m o menos y son mayormente verticales. Se desplazan dos referencias de soportal 2,38 m. Triángulos sin atribuir también ocultan. Los paños modelados no son mediciones de campo.',
      'limite':'Se omiten actores, vegetación, vehículos, mobiliario ajeno a los GLB, capas superficiales de firme y bruma. Medida de geometría presentada, sin medir color ni segmentar fotografías. Los extremos de presencia pueden estar separados por intervalos de ocultación. Una arista sin muestra puede aparecer en otro ángulo.',
      'umbral_visible_pct':.03,'revision_prioritaria_desde_pct':1,
      'triangulos_procesados':len(mundo.k),'vistas_en_eje':sum(t[1]!='toma web'for t in vistas),
      'vistas_web':sum(t[1]=='toma web'for t in vistas),
      'tramos_con_muestra_en_eje':contar(lambda t:t['grupo']!='toma web'),
      'tramos_con_muestra_en_tomas_web':contar(lambda t:t['grupo']=='toma web'),
      'tramos_con_muestra_en_alguna':contar(lambda t:True),
      'prioridad_en_conjunto':[{'id':f[0],'vista':f[-2],'maximo_pct':f[-1]}for f in z],
      'Calle_F0542_00_030':calle,
      'ensayo_dos_cuadrados':banco,
      'sha256_tomas':sha(opticas),'sha256_glb_control':sha(geom/'control_glb.json'),
      'sha256_terreno_control':sha(geom/'control_terreno.json'),'sha256_frentes':sha(geom/'Frentes.csv'),
      'credito':'Cálculo sobre DGC 40227, IGN e ITACyL, vuelo 2025 y eje © OpenStreetMap contributors. Créditos específicos en Docs/Geometria y en los estudios.'
    }
    guardar(base/'control.json',resumen)
    for f in z:print(f[0],f[1],f[6],f[11:])
    print('Calle',calle['1440'])
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as dest:
        destino=Path(dest)/'proyeccion.so'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(base/'proyeccion.cpp'),'-o',str(destino)],check=True)
        mundo=Escena(ctypes.CDLL(str(destino)))
        lector(mundo)
