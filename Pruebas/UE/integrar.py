"""Empaqueta únicamente las mallas de estudio realizadas para esta maqueta.
Acepta glTF binario 2.0 sin texturas, instancias, animación ni jerarquías.
Falla de forma explícita ante un cambio de contrato. No abre Unreal.
"""
import json
import math
import struct
import wave
import hashlib
import sys
import io
from pathlib import Path
sys.dont_write_bytecode=True
from prismas_villa import convertir
from capas import generar, cierres, sectores, ajustes, triangulos, area, lados
from puntos import generar_puntos
from tomas import generar as generar_tomas

root=Path(__file__).resolve().parents[2]
datos=root/'Content'/'Datos'
arte=root/'Arte'
ensayos=[
    (591,arte/'Geometria'/'Azogue_ensayo.glb'),
    (540,arte/'Geometria'/'Castillo_ensayo.glb'),
    (586,arte/'Referencias'/'Museo_ensayo.glb'),
    (394,arte/'Subida'/'Poniente'/'Salvador_H06.glb'),
    (551,arte/'Referencias'/'Trigo_ensayo.glb'),
    (821,arte/'Referencias'/'Plaza821_ensayo.glb'),
    (2007,arte/'Geometria'/'Carcel_ensayo.glb'),
    (2008,arte/'Referencias'/'Plaza834_ensayo.glb'),
    (2004,root/'Pruebas'/'Figuras'/'Alzado'/'Copas.glb'),
    (2009,arte/'Subida'/'Frentes'/'Bordes'/'Copas'/'Curva'/'Ramaje_UE.glb'),
    (2010,arte/'Subida'/'Ladera'/'RamajeMargen_UE.glb'),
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
            if parte in (2009,2010):
                datos_ramaje=nodo['extras']
                assert datos_ramaje['colision'] is False
                assert datos_ramaje['sha256_datos']==huella((ruta.parent/'Ramaje.json').read_bytes())
                assert datos_ramaje['sha256_modulo']==huella((ruta.parent/'ramaje.js').read_bytes())
            else:assert 'EPSG:25830' in epsg or parte>=2100,ruta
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
            # VIS1 reserva el byte superior del tono de emergencia para el
            # material. Las coordenadas de la primitiva permanecen en metros.
            acabado=mat['name'].split(' · ')[0]
            if mat['name'] in ('Sillería · Regidor','Mampostería · Castillo'):
                assert not figura and parte==540 and 'TEXCOORD_0' in prim['attributes']
                regidor=acabado=='Sillería'
                directorio='Regidor' if regidor else 'Torreones'
                atlas=leer(arte/'Geometria/Castillo/Materiales'/directorio/'Mapas.json')
                assert atlas['nombre']==mat['name'] and atlas['repetir']!=regidor
                assert mat['extras']['textura']==atlas['sha256']['Color.png']
                assert mat['extras']['altura']==atlas['sha256']['Altura.png']
                assert abs(mat['extras']['relieve_m']-atlas['relieve_m'])<1.e-6
                assert max(abs(1.-c) for c in color[:3])<1.e-6 and abs(pbr['roughnessFactor']-.9)<1.e-6
                base |= (16 if regidor else 17)<<24
            elif acabado in ('Mampostería','Mampostería clara'):
                assert not figura and 'TEXCOORD_0' in prim['attributes']
                if acabado=='Mampostería' and ruta.stem in ('Merlones_ensayo','Remate_ensayo'):
                    base |= 0x0c000000
                else: base |= 0x05000000 if acabado=='Mampostería clara' else 0x01000000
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
    if parte in (2009,2010):
        assert resumen.get('colision') is False and resumen['color_lineal'] and resumen['escala_m']==1
        assert informe['vertices']==resumen['malla']['vertices']
        informe.update(sobre_parte=resumen['sobre_parte'],ficha_sha256=huella(ruta.with_suffix('.json').read_bytes()))
    return salida,informe

def descomponer_fueros(ruta,objetos,meta):
    # Las 22 siluetas agrupan 149 secciones transversales. La altura del
    # pretil sobre la calle no mide el espesor del muro hasta su apoyo.
    perfil=ruta.parent/'Fueros'/'Perfil.json'
    f=leer(perfil)
    assert f['crs']=='EPSG:25830' and f['origen']==[437250,4572050,900]
    a,b,t,z=f['calle'],f['exterior'],f['z_remate'],f['z_base']
    assert len(a)==len(b)==len(t)==len(z)==150 and len(objetos)==22
    meta.update(perfil=perfil.relative_to(root).as_posix(),perfil_sha256=huella(perfil.read_bytes()))
    piezas=[]
    for k,origen in enumerate(objetos):
        inicio=k*7
        fin=min(inicio+7,len(a)-1)
        esquina=f['esquina'] if fin==len(a)-1 else []
        assert origen['puntos']==a[inicio:fin+1]+esquina+b[inicio:fin+1][::-1]
        assert origen['Zsuperior']==max(t[inicio:fin+1])
        # El último empalme conserva los dos vértices de la esquina.
        grupo=[]
        for j in range(inicio,fin):
            pol=[a[j],a[j+1]]+(esquina if j==fin-1 else [])+[b[j+1],b[j]]
            for puntos in ([pol] if len(pol)==4 else list(triangulos(pol))):
                techo=origen['Zsuperior']
                apoyo=min(z[j],z[j+1])
                grupo.append(dict(objeto=k,puntos=puntos,alto=techo-apoyo,Zinferior=apoyo,Zsuperior=techo))
        assert abs(sum(abs(area(d['puntos'])) for d in grupo)-abs(area(origen['puntos'])))<1.e-9
        aristas={}
        for d in grupo:
            for u,v in lados(d['puntos']):
                llave=tuple(sorted([tuple(u),tuple(v)]))
                aristas[llave]=aristas.get(llave,0)+1
        assert set(aristas.values())=={1,2}
        assert {l for l,v in aristas.items() if v==1}=={tuple(sorted([tuple(u),tuple(v)])) for u,v in lados(origen['puntos'])}
        piezas.extend(grupo)
    meta['prismas']=len(piezas)
    assert len(piezas)==152
    return piezas

def lotes(base,ocultas):
    # Las secciones 2100 en adelante son locales al paquete. Las referencias persistentes
    # son los números de parte y las rutas de los modelos, nunca estos números de sección.
    conocidas={p.resolve() for _,p in base}
    # La versión anterior conserva su ruta para contraste. No duplicar iglesia ni pilastras.
    conocidas.add((arte/'Referencias'/'Salvador_ensayo.glb').resolve())
    catalogo={}
    muebles=[]
    # La selección activa se publica directamente en el primer nivel de cada colección.
    # Los directorios de estudio pueden conservar copias y propuestas con el mismo nombre.
    nuevas=[p for p in arte.glob('*/*_ensayo.glb') if p.parent.name!='Temporal' and p.resolve() not in conocidas]
    nuevas.sort(key=lambda p:p.relative_to(arte).as_posix().casefold())
    assert len({p.stem.casefold() for p in nuevas})==len(nuevas),'Lotes activos repetidos'
    # El estudio de la iglesia ya tenía el índice 394 en VIS1. Añadir los prismas
    # de la pilastra al final conserva tanto ese índice como el orden del resto.
    iglesia=next(p for i,p in base if i==394)
    for ruta in nuevas+[iglesia]:
        ficha=ruta.with_suffix('.json')
        assert ficha.is_file(),f'Falta la ficha de geometría {ficha}'
        doc=leer(ficha)
        quita=doc.get('sustituye_visual',[])
        apoya=doc.get('sobre_parte',[])
        for lista in (quita,apoya):
            assert isinstance(lista,list) and all(type(n) is int and 0<=n<1123 and n!=591 for n in lista),ficha
        assert quita or apoya or doc.get('mobiliario'),f'Faltan huellas en {ficha}'
        assert len(set(quita+apoya))==len(quita+apoya),f'Repeticiones en {ficha}'
        assert not set(quita)&ocultas,f'Revisar sustituciones duplicadas en {ficha}: {set(quita)&ocultas}'
        ocultas.update(quita)
        parte=394 if ruta==iglesia else 2100+len(catalogo)
        if parte==394:
            assert quita==[394,395,396] and doc['malla']['triangulos']==50368
            assert doc['sha256']==huella(ruta.read_bytes())
        assert parte<5000
        meta={'sustituye_visual':quita,'sobre_parte':apoya,'ficha_sha256':huella(ficha.read_bytes())}
        if doc.get('mobiliario'):
            m=(ficha.parent/doc['mobiliario']).resolve()
            if parte==394:
                assert m==(arte/'Referencias'/'mobiliario_salvador.json').resolve()
            else:
                assert m.is_relative_to(ficha.resolve().parent) and m.suffix=='.json'
            objetos=leer(m)
            if parte==394: assert len(objetos)==2
            if m.name=='mobiliario_fernan12.json':
                assert len(objetos)==9 and all(len(o['puntos'])==4 and 'Zinferior' in o and 'Zsuperior' in o for o in objetos)
            assert objetos and isinstance(objetos,list)
            formas=descomponer_fueros(m,objetos,meta) if m.name=='mobiliario_fueros.json' else objetos
            if parte>=2100 and m.is_relative_to(arte/'Villa') and any('Zsuperior'in o and 'Zinferior' not in o for o in objetos):
                formas=convertir(root,m,objetos,meta)
            for i,o in enumerate(formas):
                assert isinstance(o,dict) and .04<=o['alto']<=12
                pts=o['puntos']
                assert 3<=len(pts)<=32 and all(len(p)==2 and max(map(abs,p))<745 for p in pts)
                assert all(.005<math.dist(a,b)<35 for a,b in zip(pts,pts[1:]+pts[:1]))
                giro=[(b[0]-a[0])*(c[1]-b[1])-(c[0]-b[0])*(b[1]-a[1])
                      for a,b,c in zip(pts,pts[1:]+pts[:1],pts[2:]+pts[:2])]
                assert max(giro)*min(giro)>0, f'Contorno de {m} no convexo'
                pieza={'lote':parte,'objeto':o.get('objeto',i),'puntos':pts,'alto':o['alto']}
                if 'Zsuperior' in o or 'Zinferior' in o:
                    techo,suelo=o['Zsuperior'],o['Zinferior']
                    assert -250.<suelo<techo<250. and .04<=techo-suelo<=12.
                    pieza.update(Zinferior=suelo,Zsuperior=techo)
                muebles.append(pieza)
            meta.update(mobiliario=m.relative_to(root).as_posix(),mobiliario_sha256=huella(m.read_bytes()),objetos=len(objetos))
        catalogo[parte]=meta
        if ruta!=iglesia:base.append((parte,ruta))
    return catalogo,muebles

def revisar_lote(meta,partes):
    # La caja de la pieza ha de encontrarse en las huellas declaradas. Rechaza traslaciones
    # de origen, inversiones de norte o cambios de escala detectables en este control amplio.
    a,b=meta['minimo_ENU_m'],meta['maximo_ENU_m']
    lista=meta['sustituye_visual']+meta['sobre_parte']
    anillos=[pt for n in lista for pol in partes[n][1] for pt in pol]
    # Algunas colecciones incorporan pavimento, pretiles y mobiliario fuera
    # de la parcela. Su extensión se coteja con la rasante del mismo estudio.
    seleccion={'Arte/Villa/Ortigales_ensayo.glb':('Ortigales/Calzada.json','vertices'),
               'Arte/Villa/Pares_ensayo.glb':('Pares/Calzada.json','vertices'),
               'Arte/Villa/Pena_ensayo.glb':('LaPena/Barrio.json','puntos')}
    if meta['archivo'] in seleccion:
        ruta,campo=seleccion[meta['archivo']]
        fuente=arte/'Villa'/ruta
        plantas=leer(fuente)[campo]
        assert lista and plantas and all(len(p)==3 for p in plantas)
        anillos.extend(plantas)
        meta.update(rasante_visita=fuente.relative_to(root).as_posix(),rasante_visita_sha256=huella(fuente.read_bytes()))
        for k in (0,1):
            assert min(p[k] for p in anillos)-3.<a[k]<b[k]<max(p[k] for p in anillos)+3.,meta['archivo']
    if not lista:
        # Un lote exento se contrasta con sus huellas de mobiliario, sin
        # atribuirlo a edificios próximos ni ocultar piezas catastrales.
        anillos=[p for registro in leer(root/meta['mobiliario']) for p in registro['puntos']]
        assert anillos and all(a[k]-2.<=p[k]<=b[k]+2. for p in anillos for k in (0,1)),meta['archivo']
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

def control_azogue(anillos,ejes):
    # La sección recta de prueba está delimitada por los dos pies de la envolvente.
    # El orden de sus vértices se valida antes de calcular los centros de los umbrales.
    sur,norte=anillos
    assert len(sur)==4 and len(norte)==5
    este=(sur[-1],norte[-1])
    oeste=(sur[0],norte[-2])
    assert all(2.07<math.dist(a,b)<2.16 for a,b in (este,oeste))
    umbrales=[[(x+y)*.5 for x,y in zip(a,b)] for a,b in (este,oeste)]
    assert 5.2<math.dist(*umbrales)<5.6
    r=dict(ejes)['31729919'][:6]
    assert r[2]==[-3.83,76.62]
    delta=sum(math.dist(a,b) for a,b in zip([r[1]]+umbrales,umbrales+[r[3]]))-math.dist(r[1],r[2])-math.dist(r[2],r[3])
    return dict(descripcion='Maniobra peatonal por el centro de los dos umbrales. Solo laboratorio, sin modificar la cartografía.',
                eje='31729919',indice=2,punto_osm=r[2],umbrales=umbrales,diferencia_m=delta)

def voces():
    # Nueve tomas originales. Se empaquetan como PCM intercalado de un canal.
    banco=root/'Pruebas'/'Figuras'/'Fauna'
    info={v['nombre']:v for v in leer(banco/'banco.json')}
    cuentas=[]
    salidas=[]
    for grupo in ('balido','resuello','resoplido'):
        for i in range(3):
            nombre=f'{grupo}{i}.wav'
            meta=info[nombre]
            ruta=banco/'Banco'/nombre
            assert meta['sha256']==huella(ruta.read_bytes())
            with wave.open(str(ruta),'rb') as f:
                assert f.getframerate()==24000 and f.getsampwidth()==2 and f.getnchannels()==1
                n=f.getnframes()
                assert n==meta['muestras'] and 1200<=n<=72000
                cuentas.append(n)
                salidas.append(f.readframes(n))
    print(f'Voces · {len(cuentas)} clips, {sum(cuentas)} muestras, 24 kHz mono PCM16.')
    return struct.pack('<4s10I',b'FAU1',24000,*cuentas)+b''.join(salidas)

def recorte(arte,omitidas):
    originales=[]
    exteriores=[]
    for f in sorted((arte/'Nube').glob('bajo[0-9][0-9][0-9][0-9].json')):
        d=leer(f)
        assert f.stem==f"bajo{d['parte']:04d}"
        assert d['n_mascara']==len(d['indices']) and d['n_cortes']==len(d['cortes'])
        originales.extend(d['indices'])
        for corte in d['cortes']:
            i=corte['indice']
            originales.append(i)
            for t in corte['triangulos']:
                assert len(t)==3 and all(len(p)==3 for p in t)
                exteriores.append(struct.pack('<I9f',i,*(v for p in t for v in p)))
    assert originales and exteriores and len(originales)==len(set(originales))
    prohibidas={2*(i*610+j)+l for i,j in omitidas for l in (0,1)}
    assert all(0<=i<744200 and i not in prohibidas for i in originales)
    print(f"REC1 · {len(originales)} caras conservadas en la colisión, {len(exteriores)} cortes de presentación.")
    return struct.pack(f'<4sII{len(originales)}I',b'REC1',len(originales),len(exteriores),*sorted(originales))+b''.join(exteriores)

def envolver_borde(c,v,t):
    return struct.pack('<4s3I',b'BOR1',len(c),len(v),len(t))+b''.join(
        struct.pack(fmt,*valores) for fmt,grupo in [('<2I',c),('<3f',v),('<4I',t)] for valores in grupo)

def tabicas():
    # Extensión exclusivamente de presentación de REC1. El perfil de marcha
    # continúa íntegro en Borde.spl y nunca se desactiva su colisión.
    primero=0
    for fichero in ajustes(arte):
        perfil=leer(fichero)
        if fichero.name=='Perfil_2.json':break
        primero+=len(perfil['triangulos'])
    else:raise ValueError('Falta el perfil continuo de la Subida')
    visible=leer(arte/'Subida'/'Tabicas'/'Visible.json')
    c,v,t=[visible[k] for k in ('celdas','vertices','triangulos')]
    assert sorted(perfil['celdas'])==sorted(c) and len(c)==len(set(map(tuple,c)))==121
    assert len(perfil['triangulos'])==898 and len(v)==2647 and len(t)==5222
    def perimetro(pieza):
        from collections import Counter
        xyz=[struct.pack('<3f',*q) for q in pieza['vertices']]
        aristas=Counter(tuple(sorted((xyz[h],xyz[k])))
                       for i,j,l,_ in pieza['triangulos'] for h,k in ((i,j),(j,l),(l,i)))
        assert set(aristas.values())=={1,2}
        return {arista for arista,n in aristas.items() if n==1}
    assert perimetro(visible)==perimetro(perfil) and len(perimetro(perfil))==70
    f32=[struct.unpack('<3f',struct.pack('<3f',*p)) for p in v]
    for i,j,k,m in t:
        assert m in (0,1)
        s=area([f32[i],f32[j],f32[k]])
        assert s>0. if not m else abs(s)<1.e-10
    assert sum(m for i,j,k,m in t)==220
    print('TAB1 · cinco tramos de presentación, 5.002 caras de suelo y 220 verticales sobre 121 celdas.')
    return struct.pack('<4sII',b'TAB1',primero,len(perfil['triangulos']))+envolver_borde(c,v,t)

def preparar():
    secciones=[]
    fichas=[]
    ocultas={540,551,586}
    cubierta=arte/'Villa'/'Casco'/'Casco_2025.glb'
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
    assert 571 in ocultas and sum(571 in f['sustituye_visual'] for f in catalogo.values())==1
    assert sum(571 in f['sobre_parte'] for f in catalogo.values())==1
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
    print(f'Fichas con contornos de estudio · {len(catalogo)} GLB, {len(muebles)} obstáculos. Total de sustituciones visuales sin contar 0591: {len(ocultas)}.')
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
        datos/'firmes.json':json.dumps([o for p,panos in sectores(arte) for o in panos],ensure_ascii=False,indent=2).encode('utf-8'),
        datos/'Fotografias.csv':(arte/'Referencias'/'Fotografias.csv').read_bytes(),
        datos/'mobiliario_trigo.json':(arte/'Referencias'/'mobiliario_trigo.json').read_bytes(),
        **{datos/f:(root/'PrototipoWeb'/f).read_bytes() for f in ['lugares.json','mision.json','voces.json','control.json','cotasVuelo.json']},
    }
    salidas.update(personajes())
    salidas[datos/'Fauna.spl']=voces()
    salidas[datos/'Camaras.spl']=generar_tomas()
    salidas[datos/'Puntos.spl'],salidas[datos/'Puntos.json']=generar_puntos()
    # Estos remiendos pertenecen a la rasante física de 2025 y comparten
    # orientación. Se numeran de nuevo sin mover los vértices.
    celdas,vertices,triangulos=[],[],[]
    indice={}
    for ruta in ajustes(arte):
        estudio=leer(ruta)
        if ruta.name in ('Borde.json','Pie0583.json','Pie0591.json','PieFueros.json'):
            assert estudio['origen']==[437250,4572050,900] and estudio['crs']=='EPSG:25830'
        c,v,t=[estudio[k] for k in ('celdas','vertices','triangulos')]
        assert c and all(0<=i<610 and 0<=j<610 for i,j in c)
        assert all(0<=n<len(v) for f in t for n in f[:3])
        assert all(f[3] in [0,1,2] for f in t)
        celdas.extend(c)
        # El pretil y el desembarco comparten 11 apoyos en el borde.
        # Perfil_2 añade otros seis puntos comunes con el remiendo contiguo.
        # 0583 y 0584 tienen un único punto en común, sin compartir arista.
        # Se deduplican por la terna completa, nunca por XY en un muro.
        ids=[]
        for punto in v:
            clave=tuple(punto)
            if clave not in indice:
                indice[clave]=len(vertices)
                vertices.append(punto)
            ids.append(indice[clave])
        triangulos.extend((ids[i],ids[j],ids[k],m) for i,j,k,m in t)
    assert len(set(tuple(c) for c in celdas))==len(celdas)
    salidas[datos/'Borde.spl']=envolver_borde(celdas,vertices,triangulos)
    print(f'Borde · {len(celdas)} celdas excluidas, {len(vertices)} vértices y {len(triangulos)} triángulos.')
    salidas[datos/'Recorte.spl']=recorte(arte,celdas)+tabicas()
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
        paso=control_azogue(leer(arte/'Geometria'/'azogue_pies.json'),ejes)
        salidas[datos/'PasoAzogue.json']=json.dumps(paso,ensure_ascii=False,indent=2).encode('utf-8')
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
    if id==7:
        assert partes[1]['nombre']=='Testera y cabezada'
        assert len(partes)==18 and partes[-1]['nombre']=='Rotura y cabos del remiendo'
        assert partes[-1]['inicio']==4479 and partes[-1]['cantidad']==118
        assert partes[0]['base']==partes[-1]['base'] and all(p[0]==p[-1] for p in cuadros)
        assert partes[1]['base'][12:]==[0,1.481,-.83,1], 'Actualizar el anclaje en Ciclo::Testera'
    if id>=25:
        assert clave['velocidad']==0 and clave['duracion']==12 and clave['fps']==10 and len(cuadros)==120
        assert partes[3]['nombre'].startswith('Antebr')
        assert [i for i,t in enumerate(partes) if t['nombre'].startswith('Zapato')]==[
            [9,12],[8,10],[8,10],[8,11],[8,11],[8,10],[8,11]][id-25]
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
    base=root/'Pruebas'/'Figuras'
    fila=leer(base/'Espera'/'GLB'/'Fila.json')['integrantes']
    assert len(fila)==7 and [v['id'] for v in fila]==[f'fila{i}' for i in range(7)]
    modelos.extend(v['id'] for v in fila)
    trozos=[]
    fichas=[]
    ciclos=[]
    for i,nombre in enumerate(modelos):
        carpeta=base/'Espera'/'GLB' if i>=25 else base/'GLB'
        bloques,meta=extraer(carpeta/(nombre+'.glb'),i,True)
        if i>=25:
            k=i-25
            f=fila[k]
            assert abs(f['este']-(25.65-.82*k))<1e-8 and abs(f['norte']-(-37.4-.39*k))<1e-8
            assert meta['sha256']==f['sha256'] and meta['vertices']==f['vertices'] and meta['triangulos']==f['caras']
            meta['espera']={campo:f[campo] for campo in ('este','norte','z','rumbo','desviorad')}
        assert len(bloques)==1
        trozos.append(bloques[0][0])
        if i>=25 or nombre in ('elvira','mula','vecino','vecina','lope'):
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
