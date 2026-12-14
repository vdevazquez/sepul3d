"""Canales orientados por planos de las cubiertas rotuladas Teja en el taller.
Acabado compartido entre la visita y Blender. Se mantienen los colores y UV
en las piezas de remate modeladas en volumen (aristas, vuelos y aleros).
La ortofoto y el RGB de la nube solo modulan el tinte de los paños grandes.
"""
import sys, json, re, hashlib, struct, numpy as np
from pathlib import Path
from collections import Counter
import base64
from collections import defaultdict
from shapely import polygons,get_parts,union_all,Point
from shapely.geometry import Polygon
from datos import construir,escribir,casa,web as base,sha,leer_muestras
sys.path.insert(0,str(casa/'Faldones'))
from tintos import Foto,tinte,pixeles
from generar import tono
def glbs():
 for i in ('modelos.js','lotes.js'):
    for f in re.findall(r"import .*? from ['\"](.+?\.glb)['\"]",(base/i).read_text()):
        if 'Villa/' in f:continue
        yield (base/f).resolve()
def caras(path):
    glb=path.read_bytes()
    n=struct.unpack_from('<I',glb,12)[0]
    doc=json.loads(glb[20:20+n])
    def datos(i):
        acc=doc['accessors'][i];vis=doc['bufferViews'][acc['bufferView']]
        a=n+28+acc.get('byteOffset',0)+vis.get('byteOffset',0)
        col={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[acc['type']]
        assert 'byteStride'not in vis
        return np.frombuffer(glb,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[acc['componentType']],col*acc['count'],a).reshape(-1,col)
    for o in doc['nodes']:
        if 'mesh'not in o: continue
        for m in doc['meshes'][o['mesh']]['primitives']:
            t=doc['materials'][m['material']]['name']
            yield t,datos(m['indices']).reshape(-1,3),{k:datos(i) for k,i in m['attributes'].items()},o
def pendientes(ids,d,o):
    assert np.array_equal(o.get('scale',[1,1,1]),[1,1,1])and 'matrix'not in o and 'rotation'not in o
    p=d['POSITION'].astype(float)
    v=(p+o.get('translation',[0,0,0]))[:,[0,2,1]]*[1,-1,1]
    f=v[ids];n=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]);a=.5*np.linalg.norm(n,axis=1)
    p=(n[:,2]>.72*2*a)&(n[:,2]<.9984*2*a)
    b=-n[:,:2]/np.where(p,n[:,2],1)[:,None]
    return f,b,a,p
def paños(ids,d,o):
    f,b,a,p=pendientes(ids,d,o)
    # Las piezas del mismo plano conservan su dirección incluso si se han
    # separado vértices para representar juntas, materiales o esquinas.
    aristas=defaultdict(list)
    for i in np.where(p)[0]:
        xyz=[tuple(x)for x in np.rint(f[i]*1000.).astype(int)]
        for k in range(3):
            aristas[tuple(sorted((xyz[k],xyz[k-1])))].append(i)
    vecinos=[set()for _ in ids]
    for vec in aristas.values():
        if len(vec)>1:
            for i in vec:vecinos[i].update(vec)
    pendiente=list(p)
    grupos=[]
    for i in np.argsort(-a,kind='stable'):
        if not pendiente[i]:continue
        vis={i};paso=[i];pendiente[i]=False
        orient=b[i].copy();area=a[i]
        while paso:
            nodo=paso.pop()
            for k in sorted(vecinos[nodo]):
                if not pendiente[k]:continue
                if np.sum((b[k]-orient)**2)>.18**2:continue
                if np.sum((b[k]-b[nodo])**2)>.26**2:continue
                orient+=(b[k]-orient)*a[k]/(area+a[k]);area+=a[k]
                pendiente[k]=False;vis.add(k);paso.append(k)
        if area<.98:continue
        j=np.asarray(sorted(vis),int)
        t=f[j].reshape(-1,3)
        w=np.sqrt(np.repeat(a[j],3))
        tc=t.mean(0)
        u=np.linalg.lstsq((t-tc)[:,:2]*w[:,None],(t[:,2]-tc[2])*w,rcond=1e-8)[0]
        if not .089<np.linalg.norm(u)<1.03:continue
        # El ancho menor evita atribuir una segunda trama a piezas estrechas
        # que ya tienen sección de teja en la geometría del archivo fuente.
        if np.linalg.svd(t[:,:2]-tc[:2],compute_uv=False)[1]/np.sqrt(len(t))<.144:continue
        grupos.append((j,u))
    return f,a,p,grupos

def prolongar(ids,f,a,grupos):
    # Las cumbreras trianguladas desde la nube se apartan del plano medio.
    # Heredar solo por arista en la misma superficie, nunca a través de un
    # caballete exento o una teja que ya tiene modelado el canal en sección.
    import heapq
    color=np.zeros(len(ids),int)
    semillas=np.zeros(len(ids),bool)
    if not grupos:return grupos,semillas,np.zeros(len(ids),bool)
    n=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])/np.maximum(1.e-11,2*a[:,None])
    vecinos=[set()for _ in ids]
    borde=defaultdict(list)
    for i in np.where(n[:,2]>.18)[0]:
        xyz=[tuple(x)for x in np.rint(f[i]*1000).astype(int)]
        for h in range(3):
            borde[tuple(sorted((xyz[h],xyz[h-1])))].append(i)
    for v in borde.values():
        if len(v)>1:
            for i in v:vecinos[i].update(v)
    penalizacion=np.full(len(ids),np.inf)
    cola=[];plano=np.zeros((len(grupos)+1,3))
    for g,(j,u)in enumerate(grupos,1):
        color[j]=g;semillas[j]=True
        plano[g]=np.r_[-u,1]/np.hypot(1,np.linalg.norm(u))
        penalizacion[j]=0
        cola.extend((0,int(i),g)for i in j if vecinos[i])
    heapq.heapify(cola)
    while cola:
        d,i,g=heapq.heappop(cola)
        if d>penalizacion[i]:continue
        for k in sorted(vecinos[i]):
            if semillas[k]:continue
            ds=max(0.,1.-np.dot(plano[g],n[k]))
            e=d+.06+ds+max(0.,1.-np.dot(n[k],n[i]))*.48
            if e>=penalizacion[k]or e>4.5:continue
            color[k]=g;penalizacion[k]=e;heapq.heappush(cola,(e,k,g))
    vect=np.sum(n*plano[color],axis=1)
    solo=(color>0)&(vect<.938)
    # El vértice común de dos triángulos del glTF debe tener un único uso.
    # Un paño deformaría el patrón en rostros muy oblicuos. Allí solo se
    # prolonga el tinte y queda activa la textura de grano fino del original.
    while True:
        par=np.zeros(1+int(ids.max()),bool)
        par[ids[solo]]=True
        ampliar=np.any(par[ids],axis=1)&(color!=0)
        if np.array_equal(ampliar,solo):break
        solo=ampliar
    return [(np.flatnonzero(color==g),u)for g,(_,u)in enumerate(grupos,1)],semillas,solo
def sin_cruces(ids,d,grupos):
    # Si una cara inclinada continúa en una plana sin desdoblar el vértice,
    # conservar el detalle original en ambas evita contaminar los remates.
    tipos=np.zeros(len(ids),int)
    for k,(j,_)in enumerate(grupos,1):tipos[j]=k
    descartadas=0
    while True:
        mx=np.zeros(len(d['POSITION']),int);mn=mx+10000
        np.maximum.at(mx,ids,tipos[:,None]);np.minimum.at(mn,ids,tipos[:,None])
        if not np.any(mn<mx):break
        perder=np.any((mn<mx)[ids],axis=1)&(tipos>0)
        assert any(perder)
        descartadas+=int(sum(perder))
        tipos[perder]=0
    return [(np.flatnonzero(tipos==k),u)for k,(_,u)in enumerate(grupos,1)if np.any(tipos==k)],descartadas
def muestras(f,u,foto,eco):
    # Erosión de bordes en planta y límite de cota para no tomar el
    # pavimento de la calle ni la cubierta de otra planta por transparencia.
    forma=union_all(polygons(f[:,:,:2]),grid_size=.0001)
    pol=max((p for p in get_parts(forma)if p.geom_type=='Polygon'),key=lambda p:p.area)
    suelo=pixeles(pol,.32)
    if len(suelo)<14:suelo=pixeles(pol,.145)
    pts,rgb,_=eco(pol,.186)
    cota=np.median(f[:,:,2]-f[:,:,:2]@u)
    dif=pts[:,2]-pts[:,:2]@u-cota
    toma=abs(dif)<1.5
    c,x,v,k=tinte(foto.extraer(suelo))
    l,y,w,j=tinte(rgb[toma])
    cal=dict(orto=c.astype(int).tolist(),retorno=l.astype(int).tolist(),puntos=[len(suelo),int(sum(toma))],
        calido=[round(h,3)for h in (x,y)],verde=[round(h,3)for h in (v,w)],desviacion=[round(h,2)for h in (k,j)])
    col=tono(cal)[0]
    # El taller ya clasificó el material como teja. Se atenúa el tinte
    # cuando solo hay una fecha útil, sombra intensa, vegetación o poca área.
    n1,n2=cal['puntos']
    calidad=.82
    if n1<9 and n2<6:calidad=0.
    elif n1<19 or n2<7:calidad=.59
    if max(cal['verde'])>.13:calidad*=.58
    if min(c.mean(),l.mean())<74:calidad*=.81
    if max(c.mean(),l.mean())<63:calidad*=.23
    if n1>=5 and n2>=5 and np.max(abs(l-c))>76:calidad*=.61
    cal.update(mediana_m=round(float(np.median(abs(dif))),4)if len(dif)else None,
               ecos_excluidos=len(dif)-int(sum(toma)))
    return col,round(calidad*1000),cal
def limatesas(f,conf,vectores,mediciones):
    # Corregir los tintes débiles solo con paños de la misma malla y que
    # comparten arista con el actual. No tomar colores a través de la calle.
    n=len(vectores)
    longitudes=np.zeros((n,n))
    aristas=defaultdict(list)
    for i in np.where(conf>0)[0]:
        k=int(conf[i]&127)-1
        xyz=[tuple(x)for x in np.rint(f[i]*1000.).astype(int)]
        for j in range(3):
            aristas[tuple(sorted((xyz[j],xyz[j-1])))].append(k)
    for (p,q),ks in aristas.items():
        if len(ks)!=2 or ks[0]==ks[1]:continue
        k,j=ks
        d=np.linalg.norm(np.array(p)-q)/1000
        longitudes[k,j]+=d;longitudes[j,k]+=d
    medios=np.asarray(vectores,float)
    ajustes=0
    for i,(v,r) in enumerate(zip(vectores,mediciones)):
        if v[-1]>=705:continue
        # Solo si hay evidencia suficiente en al menos una cara vecina.
        pesos=longitudes[i]*(medios[:,-1]>=705)*medios[:,-1]/1000
        if pesos.sum()<.26:continue
        vecino=np.average(medios[:,2:5],axis=0,weights=pesos)
        w=.83-.51*(v[-1]/820)
        propuesta=np.rint(vecino*w+(1-w)*medios[i,2:5]).astype(int).tolist()
        datos=dict(peso_original=v[-1],rgb_original=v[2:5],aristas={int(h+1):round(float(longitudes[i,h]),4)for h in np.where(pesos>0)[0]})
        v[2:5]=propuesta;v[-1]=int(round(v[-1]*(1-w)+w*820))
        r.update(rgb=propuesta,peso=v[-1],apoyo_contiguo=datos)
        ajustes+=1
    return ajustes
def calcular(archivo,destino):
    from leer_canales import firma
    destino.mkdir(parents=True,exist_ok=True)
    foto=Foto();eco=construir(leer_muestras(archivo))
    tabla={};referencias={};detalle={}
    total=Counter()
    area_teja=0.
    for path in glbs():
        for t,ids,d,o in caras(path):
            if not t.startswith('Teja · '):continue
            assert t not in tabla,t
            f,a,p,grupos=paños(ids,d,o)
            grupos,semillas,solo=prolongar(ids,f,a,grupos)
            grupos,n=sin_cruces(ids,d,grupos)
            conf=np.zeros(len(ids),dtype='u1')
            vectores=[];mediciones=[]
            assert len(grupos)<128
            for k,(seleccion,u)in enumerate(grupos,1):
                assert not any(conf[seleccion])
                muestra=seleccion[semillas[seleccion]]
                if not len(muestra):muestra=seleccion
                color,peso,datos=muestras(f[muestra],u,foto,eco)
                # Corregir en espacio lineal parte de la iluminación ya presente
                # en la ortofoto. Se guardan ambos valores para su inspección.
                datos['antes_de_corregir_luz']=color
                color=np.rint(np.asarray(color)*[.867,.893,.858]).astype(int).tolist()
                corr=seleccion[solo[seleccion]]
                seleccion=seleccion[~solo[seleccion]]
                assert len(seleccion)
                conf[seleccion]=k
                conf[corr]=128+k
                datos['tinte_sin_patron']=len(corr)
                datos['area_solo_color_m2']=round(float(a[corr].sum()),4)
                vectores.append([*np.rint(u*1.e5).astype(int).tolist(),*color,peso])
                mediciones.append(dict(n=k,caras=len(seleccion),area_inclinada_m2=round(float(a[seleccion].sum()),4),
                   rgb=color,peso=peso,**datos))
            contiguos=limatesas(f,conf,vectores,mediciones)
            pos=d['POSITION'][:,[0,2,1]]*[1,-1,1]
            extra=np.asarray(o.get('translation',[0,0,0]))[[0,2,1]]*[1,-1,1]
            referencias[t]=dict(archivo=str(path.relative_to(base.parent)),sha256=sha(path),pivote=extra.tolist(),
              posiciones_locales=firma(pos[ids]),triangulos=len(ids),descartadas=n,paños=mediciones)
            tabla[t]=[len(pos),len(ids),base64.b64encode(conf.tobytes()).decode('ascii'),vectores]
            assert not np.intersect1d(ids[conf>128],ids[conf<128]).size
            area_teja+=float(a[(conf>0)&(conf<128)].sum())
            total.update(dict(contiguos=contiguos,modelos=1,con_trama=int(bool(grupos)),paños=len(vectores),triangulos=len(ids),
                 orientados=int(sum((conf>0)&(conf<128))),solo_color=int(sum(conf>=128)),tinte_de_vuelo=sum(r.get('apoyo_contiguo',{}).get('peso_original',r['peso'])>0 for r in mediciones),descartadas=n))
    (destino/'Canales.json').write_text(json.dumps(tabla,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
    resumen=dict(total,sha256=sha(destino/'Canales.json'),area_inclinada_m2=round(area_teja,3))
    escribir(destino/'Estudio.json',dict(resumen,modelos_origen=referencias))
    print(resumen)
if __name__=='__main__':calcular(Path(sys.argv[1]),Path(sys.argv[2])if len(sys.argv)>2 else casa/'Canales')
