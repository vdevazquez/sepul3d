"""Empaqueta únicamente las mallas de estudio realizadas para esta maqueta.
Acepta glTF binario 2.0 sin texturas, instancias, animación ni jerarquías.
Falla de forma explícita ante un cambio de contrato. No abre Unreal.
"""
import json
import math
import struct
import hashlib
import sys
import io
from pathlib import Path
sys.dont_write_bytecode=True
from capas import generar, cierres, sectores
from puntos import generar_puntos

root=Path(__file__).resolve().parents[2]
datos=root/'Content'/'Datos'
arte=root/'Arte'
ensayos=[
    (591,arte/'Geometria'/'Azogue_ensayo.glb'),
    (540,arte/'Geometria'/'Castillo_ensayo.glb'),
    (586,arte/'Referencias'/'Museo_ensayo.glb'),
    (394,arte/'Referencias'/'Salvador_ensayo.glb'),
    (551,arte/'Referencias'/'Trigo_ensayo.glb'),
    (821,arte/'Referencias'/'Plaza821_ensayo.glb'),
    (2007,arte/'Geometria'/'Carcel_ensayo.glb'),
    (2008,arte/'Referencias'/'Plaza834_ensayo.glb'),
    (2004,root/'Pruebas'/'Figuras'/'Alzado'/'Copas.glb'),
    (2005,root/'Pruebas'/'Figuras'/'Alzado'/'Vehiculos.glb'),
]
def leer(p):
    return json.loads(p.read_text(encoding="utf-8"))
def huella(b): return hashlib.sha256(b).hexdigest()

def extraer(ruta,parte,figura=False):
    origen=ruta.read_bytes()
    sig,version,n,js,t=struct.unpack_from('<4sIIII',origen)
    assert (sig,version,n,t)==(b'glTF',2,len(origen),0x4e4f534a)
    doc=json.loads(origen[20:20+js])
    nb,tb=struct.unpack_from('<II',origen,20+js)
    binario=origen[28+js:]
    assert (nb,tb)==(len(binario),0x004e4942)
    assert len(doc['buffers'])==1 and not doc.get('animations') and not doc.get('textures')
    assert set(doc['scenes'][doc['scene']]['nodes'])==set(range(len(doc['nodes'])))
    def acceso(i):
        a=doc['accessors'][i]
        b=doc['bufferViews'][a['bufferView']]
        cantidad={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4}[a['type']]
        fmt=struct.Struct('<'+str(cantidad)+{5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']])
        assert not a.get('sparse') and b['buffer']==0
        pos=b.get('byteOffset',0)+a.get('byteOffset',0)
        paso=b.get('byteStride',fmt.size)
        valores=[fmt.unpack_from(binario,pos+paso*j) for j in range(a['count'])]
        if a.get('normalized'):
            divisor={5121:255.,5123:65535.}[a['componentType']]
            return [tuple(x/divisor for x in v) for v in valores]
        return valores
    salida=[]
    limites=[[float('inf')]*3,[float('-inf')]*3]
    for nodo in doc['nodes']:
        assert not any(k in nodo for k in ['matrix','rotation','scale','children','skin'])
        if not figura and parte not in (2001,2004,2005):
            epsg=nodo.get('extras',{}).get('origen_E_N_Z','')
            assert 'EPSG:25830' in epsg or parte>=2100,ruta
        tx,ty,tz=nodo.get('translation',(0,0,0))
        for prim in doc['meshes'][nodo['mesh']]['primitives']:
            assert prim.get('mode',4)==4
            mat=doc['materials'][prim['material']]
            pbr=mat['pbrMetallicRoughness']
            color=pbr.get('baseColorFactor',(1.,1.,1.,1.))
            pos,norm,col=[acceso(prim['attributes'][k]) for k in ['POSITION','NORMAL','COLOR_0']]
            uv=acceso(prim['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in prim['attributes'] else [(0.,0.)]*len(pos)
            idx=[v[0] for v in acceso(prim['indices'])]
            assert len(pos)==len(norm)==len(uv)==len(col) and max(idx)<len(pos) and len(idx)%3==0
            raw=io.BytesIO()
            medias=[0.,0.,0.]
            for (x,y,z),(nx,ny,nz),(u,v),rgb in zip(pos,norm,uv,col):
                # glTF -> ENU en metros. Las posiciones mundiales incluyen el pivote del nodo.
                enu=(tx+x,-tz-z,ty+y)
                if figura and math.hypot(nx,ny,nz)<.00001: nx,ny,nz=0,1,0
                assert abs(math.hypot(nx,ny,nz)-1)<.01
                for j,t in enumerate(enu):
                    limites[0][j]=min(limites[0][j],t)
                    limites[1][j]=max(limites[1][j],t)
                    medias[j]+=max(0.,min(1.,rgb[j]*color[j]))
                canales=[round(255*min(1.,max(0.,rgb[j]*color[j]))) for j in range(3)]
                raw.write(struct.pack('<8f4B',*enu,nx,-nz,ny,u,v,*canales,255))
            promedio=[round((v/len(pos))**(1/2.2)*255) for v in medias]
            base=(promedio[0]<<16)|(promedio[1]<<8)|promedio[2]
            header=struct.pack('<4I2f',parte,len(pos),len(idx)//3,base,pbr.get('roughnessFactor',1),pbr.get('metallicFactor',1))
            salida.append((header+raw.getvalue()+struct.pack('<%dI'%len(idx),*idx),len(pos),len(idx)//3,mat['name']))
    if not figura and parte not in (2001,2004,2005):
        resumen=leer(ruta.with_suffix('.json'))
        if parte<2100 or 'malla' in resumen:
            assert sum(t for _,_,t,_ in salida)==resumen['malla']['triangulos']
            assert len(salida)==resumen['malla']['primitivas']
            assert len(origen)==resumen['malla']['bytes']
    informe=dict(parte=parte,archivo=ruta.relative_to(root).as_posix(),sha256=huella(origen),
                 vertices=sum(n for _,n,_,_ in salida),triangulos=sum(t for _,_,t,_ in salida),
                 materiales=[s for _,_,_,s in salida],minimo_ENU_m=limites[0],maximo_ENU_m=limites[1])
    return salida,informe

def lotes(base,ocultas):
    # Las secciones 2100 en adelante son locales al paquete. Las referencias persistentes
    # son los números de parte y las rutas de los modelos, nunca estos números de sección.
    conocidas={p.resolve() for _,p in base}
    catalogo={}
    muebles=[]
    for ruta in sorted(arte.rglob('*_ensayo.glb'),key=lambda p:p.relative_to(arte).as_posix().casefold()):
        if 'Temporal' in ruta.relative_to(arte).parts or ruta.resolve() in conocidas:continue
        ficha=ruta.with_suffix('.json')
        assert ficha.is_file(),f'Falta la ficha de geometría {ficha}'
        doc=leer(ficha)
        quita=doc.get('sustituye_visual',[])
        apoya=doc.get('sobre_parte',[])
        for lista in (quita,apoya):
            assert isinstance(lista,list) and all(type(n) is int and 0<=n<1123 and n!=591 for n in lista),ficha
        assert quita or apoya,f'Faltan números de parte en {ficha}'
        assert len(set(quita+apoya))==len(quita+apoya),f'Repeticiones en {ficha}'
        assert not set(quita)&ocultas,f'Revisar sustituciones duplicadas en {ficha}: {set(quita)&ocultas}'
        ocultas.update(quita)
        parte=2100+len(catalogo)
        assert parte<5000
        meta={'sustituye_visual':quita,'sobre_parte':apoya,'ficha_sha256':huella(ficha.read_bytes())}
        if doc.get('mobiliario'):
            m=ficha.parent/doc['mobiliario']
            assert m.resolve().parent==ficha.resolve().parent and m.suffix=='.json'
            objetos=leer(m)
            assert objetos and isinstance(objetos,list)
            for i,o in enumerate(objetos):
                assert isinstance(o,dict) and .04<=o['alto']<=12
                pts=o['puntos']
                assert 3<=len(pts)<=32 and all(len(p)==2 and max(map(abs,p))<745 for p in pts)
                assert all(.04<math.dist(a,b)<35 for a,b in zip(pts,pts[1:]+pts[:1]))
                giro=[(b[0]-a[0])*(c[1]-b[1])-(c[0]-b[0])*(b[1]-a[1])
                      for a,b,c in zip(pts,pts[1:]+pts[:1],pts[2:]+pts[:2])]
                assert max(giro)*min(giro)>0, f'Contorno de {m} no convexo'
                muebles.append({'lote':parte,'objeto':i,'puntos':pts,'alto':o['alto']})
            meta.update(mobiliario=m.relative_to(root).as_posix(),mobiliario_sha256=huella(m.read_bytes()),objetos=len(objetos))
        catalogo[parte]=meta
        base.append((parte,ruta))
    return catalogo,muebles

def revisar_lote(meta,partes):
    # La caja de la pieza ha de encontrarse en las huellas declaradas. Rechaza traslaciones
    # de origen, inversiones de norte o cambios de escala detectables en este control amplio.
    a,b=meta['minimo_ENU_m'],meta['maximo_ENU_m']
    lista=meta['sustituye_visual']+meta['sobre_parte']
    anillos=[pt for n in lista for pol in partes[n][1] for pt in pol]
    for k in (0,1):
        assert min(pt[k] for pt in anillos)-12 <= a[k] < b[k] <= max(pt[k] for pt in anillos)+12,meta['archivo']
    assert 20<a[2]<b[2]<220,meta['archivo']
    for n in lista:
        for k in (0,1):
            xs=[pt[k] for pol in partes[n][1] for pt in pol]
            assert min(xs)<b[k]+5 and max(xs)>a[k]-5,(meta['archivo'],n)

def dividir_vuelo(bloques,meta):
    # La agrupación espacial en cajas independientes permite descartar los elementos lejanos.
    # No se altera ninguna cara. Las posiciones y demás atributos se copian byte por byte.
    parte=meta['parte']
    tipo='copa' if parte==2004 else 'vehiculo'
    objetos=[o for o in leer(arte/'Geometria'/'objetos_pnoa.json') if o['tipo']==tipo and not o['conflicto']]
    assert len(objetos)==(12 if parte==2004 else 3)
    assert len(bloques)==1
    bloque,n,nt,mat=bloques[0]
    puntos=[struct.unpack_from('<ff',bloque,24+i*36) for i in range(n)]
    caras=struct.iter_unpack('<III',bloque[24+n*36:])
    grupos=[[] for _ in objetos]
    coef=[]
    for o in objetos:
        a=math.radians(o['azimut'])
        coef.append((o['x'],o['y'],math.sin(a),math.cos(a),o['largo']*.5,o['ancho']*.5))
    for ids in caras:
        x=sum(puntos[i][0] for i in ids)/3
        y=sum(puntos[i][1] for i in ids)/3
        mejor=(math.inf,None)
        for i,(cx,cy,s,c,l,w) in enumerate(coef):
            dx,dy=x-cx,y-cy
            u,v=abs((s*dx+c*dy)/l),abs((c*dx-s*dy)/w)
            d=u*u+v*v if parte==2004 else max(u,v)
            mejor=min(mejor,(d,i))
        assert mejor[0]<2.5,(tipo,mejor,x,y)
        grupos[mejor[1]].extend(ids)
    nuevos=[]
    for obj,indices in zip(objetos,grupos):
        assert len(indices)>120
        usados=dict.fromkeys(indices)
        tabla={k:i for i,k in enumerate(usados)}
        cab=struct.pack('<III',parte,len(usados),len(indices)//3)+bloque[12:24]
        vertices=b''.join(bloque[24+36*k:24+36*(k+1)] for k in usados)
        local=struct.pack('<%dI'%len(indices),*(tabla[k] for k in indices))
        nuevos.append((cab+vertices+local,len(usados),len(indices)//3,mat+'_'+obj['id']))
    meta.update(vertices=sum(b[1] for b in nuevos),materiales=[b[3] for b in nuevos],objetos=len(objetos),
                elementos=[o['id'] for o in objetos])
    assert nt==sum(b[2] for b in nuevos)
    return nuevos

def preparar():
    secciones=[]
    fichas=[]
    ocultas={540,551,586,394,395,396}
    cubierta=arte/'Geometria'/'Techos'/'Casco_2025.glb'
    grupos=list(ensayos)
    if cubierta.is_file() and (cubierta.parent/'partes.json').is_file():
        cambios=leer(cubierta.parent/'partes.json')
        assert all(isinstance(k,int) and 0<=k<1123 and k!=591 for k in cambios)
        ocultas.update(cambios)
        grupos.append((2001,cubierta))
    norte=arte/'Geometria'/'Norte_ensayo.glb'
    grupos.append((2002,norte))
    assert {817,819,539,542}.isdisjoint(ocultas)
    assert 821 not in ocultas and 834 in ocultas
    ocultas.update([817,819,821])
    catalogo,muebles=lotes(grupos,ocultas)
    dgc=leer(root/'BaseOriginal'/'Base_Sepulveda'/'Volumenes_Catastro.json')
    for parte,ruta in grupos:
        bloques,meta=extraer(ruta,parte)
        if parte in (2004,2005): bloques=dividir_vuelo(bloques,meta)
        if parte in catalogo:
            meta.update(catalogo[parte])
            revisar_lote(meta,dgc)
        print(f"{ruta.name}: {meta['vertices']} vértices, {meta['triangulos']} triángulos, {len(bloques)} secciones.")
        secciones.extend(b[0] for b in bloques)
        fichas.append(meta)
    for contenido,meta in [*generar(arte),cierres(arte,ocultas)]:
        secciones.append(contenido)
        fichas.append(meta)
        print(f"{meta['materiales'][0]}: {len(meta['elementos'])} elementos, {meta['triangulos']} triángulos.")
    print(f'Lotes adicionales · {len(catalogo)} GLB, {len(muebles)} obstáculos. Total de sustituciones visuales sin contar 0591: {len(ocultas)}.')
    total_secciones=sum(len(f['materiales']) for f in fichas)
    assert total_secciones<=4096
    datos_bin=struct.pack('<4sI',b'VIS1',total_secciones)+b''.join(secciones)
    ficha=dict(descripcion='Ensayo únicamente visual, con colisiones independientes. ENU local en metros, normal ENU, UV, RGB lineal normalizado.',
               sha256=huella(datos_bin),suelo_sha256=huella((arte/'Nube'/'suelo2025.json').read_bytes()),fuentes=fichas)
    print('suelo2025.json · SHA-256',ficha['suelo_sha256'])
    calle=root/'BaseOriginal'/'Base_Sepulveda'/'Calles_OSM.json'
    if not calle.is_file():
        calle=root.parent/'Original'/'Base_Sepulveda'/'Calles_OSM.json'
    salidas={
        datos/'Ensayos.spl':datos_bin,
        datos/'Sustituidas.json':json.dumps(sorted(ocultas)).encode('utf-8'),
        datos/'Ensayos.json':json.dumps(ficha,ensure_ascii=False,indent=2).encode('utf-8'),
        datos/'mobiliario_lotes.json':json.dumps(muebles,ensure_ascii=False,indent=2).encode('utf-8'),
        datos/'mobiliario_museo.json':(arte/'Referencias'/'mobiliario_museo.json').read_bytes(),
        datos/'objetos_pnoa.json':(arte/'Geometria'/'objetos_pnoa.json').read_bytes(),
        datos/'firmes.json':json.dumps([o for p in sectores(arte) for o in leer(p)],ensure_ascii=False,indent=2).encode('utf-8'),
        datos/'Fotografias.csv':(arte/'Referencias'/'Fotografias.csv').read_bytes(),
        datos/'mobiliario_trigo.json':(arte/'Referencias'/'mobiliario_trigo.json').read_bytes(),
        **{datos/f:(root/'PrototipoWeb'/f).read_bytes() for f in ['lugares.json','mision.json','control.json','cotasVuelo.json']},
    }
    salidas.update(personajes())
    salidas[datos/'Puntos.spl'],salidas[datos/'Puntos.json']=generar_puntos()
    borde=arte/'Nube'/'Borde.json'
    if borde.is_file():
        estudio=leer(borde)
        assert estudio['origen']==[437250,4572050,900] and estudio['crs']=='EPSG:25830'
        celdas,vertices,triangulos=[estudio[k] for k in ('celdas','vertices','triangulos')]
        assert celdas and len(set(tuple(c) for c in celdas))==len(celdas)
        assert all(0<=i<610 and 0<=j<610 for i,j in celdas)
        assert all(0<=n<len(vertices) for t in triangulos for n in t[:3])
        assert all(t[3] in [0,1,2] for t in triangulos)
    else:
        celdas,vertices,triangulos=[],[],[]
    salidas[datos/'Borde.spl']=struct.pack('<4s3I',b'BOR1',len(celdas),len(vertices),len(triangulos))+b''.join(
        struct.pack(fmt,*valores) for fmt,grupo in [('<2I',celdas),('<3f',vertices),('<4I',triangulos)] for valores in grupo)
    print(f'Borde · {len(celdas)} celdas excluidas, {len(vertices)} vértices y {len(triangulos)} triángulos.')
    nube=arte/'Nube'/'suelo2025.json'
    if nube.exists():
        matriz_suelo=leer(nube)
        assert len(matriz_suelo)==611 and all(len(f)==611 for f in matriz_suelo)
        assert all(isinstance(z,(int,float)) and -250<z<250 for fila in matriz_suelo for z in fila)
        salidas[datos/'Suelo2025.spl']=struct.pack('<4sI',b'LDR1',611)+b''.join(
            struct.pack('<611f',*fila) for fila in matriz_suelo)
        print('Suelo2025 · 611 × 611 cotas, paso de 0,5 m, origen local a 900 m.')
    if calle.is_file():
        ejes=[[i,p] for n,t,p,b,u,i in leer(calle) if t=='steps' or i in ('292739224','32451203','32451172','31729919')]
        salidas[datos/'EjesOSM.json']=json.dumps(ejes).encode('utf-8')
    for f,contenido in salidas.items():
        if '--comprobar' in sys.argv:
            assert f.read_bytes()==contenido,f'Regenerar {f} con integrar.py'
        else:
            f.write_bytes(contenido)


def matriz(a):
    assert len(a)==16
    return [[a[r+c*4] for c in range(4)] for r in range(4)]

def producto(a,b):
    return [[sum(a[r][k]*b[k][c] for k in range(4)) for c in range(4)] for r in range(4)]

def inversa(a):
    m=[a[r]+[float(r==c) for c in range(4)] for r in range(4)]
    for k in range(4):
        pivote=max(range(k,4),key=lambda j:abs(m[j][k]))
        m[k],m[pivote]=m[pivote],m[k]
        factor=m[k][k]
        assert abs(factor)>1e-10
        m[k]=[x/factor for x in m[k]]
        for j in range(4):
            if k!=j: m[j]=[x-m[j][k]*y for x,y in zip(m[j],m[k])]
    return [r[4:] for r in m]

def animar(id,ruta,nv):
    clave=leer(ruta)
    partes,cuadros,anclas=clave['partes'],clave['cuadros'],clave['anclajes']
    assert len(cuadros)==len(anclas)
    assert abs(len(cuadros)-clave['fps']*clave['duracion'])<.01
    out=io.BytesIO()
    out.write(struct.pack('<4I2f',id,nv,len(partes),len(cuadros),clave['velocidad']*100,clave['duracion']))
    cambio=[[0,0,-100,0],[100,0,0,0],[0,100,0,0],[0,0,0,1]]
    inv=inversa(cambio)
    pre=[]
    offset=0
    for p in partes:
        assert p['inicio']==offset
        out.write(struct.pack('<2I',offset,p['cantidad']))
        offset+=p['cantidad']
        pre.append(producto(inversa(matriz(p['base'])),inv))
    assert offset==nv
    punto=1 if id==7 else 3
    x,y,z=anclas[0]
    ancla_0=producto(matriz(partes[punto]['base']),inversa(matriz(cuadros[0][punto])))
    xyz=[sum(v*w for v,w in zip(fila,[x,y,z,1])) for fila in ancla_0]
    out.write(struct.pack('<3f',-100*xyz[2],100*xyz[0],100*xyz[1]))
    for ancla,cuadro in zip(anclas,cuadros):
        assert len(cuadro)==len(partes)
        x,y,z=ancla
        out.write(struct.pack('<3f',-100*z,100*x,100*y))
        for m,b in zip(cuadro,pre):
            delta=producto(producto(cambio,matriz(m)),b)
            out.write(struct.pack('<12f',*(x for fila in delta[:3] for x in fila)))
    return out.getvalue()

def personajes():
    modelos='ines domingo sancha martin yusuf lope sol mula grano corral cuenta oveja1 oveja2 oveja3 huellas elvira vecino vecina puesto pan saco1 saco2 corral_abierto molino horno'.split()
    carpeta=root/'Pruebas'/'Figuras'/'GLB'
    trozos=[]
    fichas=[]
    ciclos=[]
    for i,nombre in enumerate(modelos):
        bloques,meta=extraer(carpeta/(nombre+'.glb'),i,True)
        assert len(bloques)==1
        trozos.append(bloques[0][0])
        if nombre in ('elvira','mula','vecino','vecina','lope'):
            archivo=carpeta/(nombre+'.json')
            meta['sha256_ciclo']=huella(archivo.read_bytes())
            ciclos.append(animar(i,archivo,meta['vertices']))
        fichas.append(meta)
    datos_bin=struct.pack('<4sI',b'FIG1',len(trozos))+b''.join(trozos)
    anim_bin=struct.pack('<4sI',b'ANM1',len(ciclos))+b''.join(ciclos)
    ficha=dict(descripcion='Figuras y ciclos provisionales. Coordenadas relativas al pivote. Conversión a NEU en cm.',
               sha256=huella(datos_bin),sha256_animacion=huella(anim_bin),fuentes=fichas)
    print(f"Figuras: {len(trozos)} modelos, {sum(x['triangulos'] for x in fichas)} triángulos, {len(ciclos)} ciclos animados.")
    return {datos/'Figuras.spl':datos_bin,datos/'Movimientos.spl':anim_bin,
            datos/'Figuras.json':json.dumps(ficha,ensure_ascii=False,indent=2).encode('utf-8')}
if __name__=='__main__': preparar()
