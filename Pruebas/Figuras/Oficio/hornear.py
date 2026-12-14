"""Ejecutar en Blender. Oclusión estática local por pieza articulada."""
from pathlib import Path
import tempfile,json,math,struct,hashlib,subprocess,base64,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy
d=Path(__file__).resolve().parent
inicio=time.monotonic()
with tempfile.TemporaryDirectory() as carpeta:
    ruta=Path(carpeta)/'segmentos.json'
    subprocess.run(['node',d/'segmentos.mjs',ruta],check=True)
    datos=json.loads(ruta.read_text())
radio={'Cabeza y tocado':.047,'Antebrazo y mano':.043,'Manga':.057,'Zapato':.048,
       'Jubón, manto y cinto':.108,'Saya y bajos':.08,'Lomo, cinchas, aparejo y esquila':.162,
       'Vellón y esquila':.164,'Testera y cabezada':.084,'Morro':.061,'Oreja':.036}
n=64
trayectorias=[]
for i in range(n):
    f=(i+.5)/n;a=i*math.pi*(3-math.sqrt(5))
    trayectorias.append((math.cos(a)*math.sqrt(f),math.sin(a)*math.sqrt(f),math.sqrt(1-f)))
def leer(o,k,form='fff'):return list(struct.iter_unpack('<'+form,base64.b64decode(o[k])))
def rayos(o):
    puntos=leer(o,'xyz');normales=leer(o,'norm');caras=leer(o,'tri','III')
    arbol=BVHTree.FromPolygons(puntos,caras,all_triangles=True,epsilon=0.)
    r=radio.get(o['nombre'],.065)
    # Unifica coordenadas repetidas en la costura y los polos de una esfera.
    grupos={}
    for i,p in enumerate(puntos):grupos.setdefault(tuple(round(a,6)for a in p),[]).append(i)
    dest=bytearray(len(puntos))
    for ids in grupos.values():
        eje=sum((Vector(normales[i])for i in ids),Vector((0,0,0)))
        if eje.length<.0001:eje=Vector((0,1,0))
        eje.normalize()
        u=eje.orthogonal().normalized()
        v=eje.cross(u)
        p=Vector(puntos[ids[0]])+eje*.0012
        oculto=0
        for a,b,c in trayectorias:
            direccion=u*a+v*b+eje*c
            distancia=arbol.ray_cast(p,direccion,r)[3]
            if distancia is not None:oculto+=(1-distancia/r)**1.43
        val=min(255,max(0,round(255*oculto/n)))
        for i in ids:dest[i]=val
    return bytes(dest),len(grupos)*n
banco={};resultado={};registro={};total=0
for id,segmentos in datos.items():
    salida=bytearray()
    for pieza in segmentos:
        clave=hashlib.sha256(json.dumps(pieza).encode()).hexdigest()
        if clave not in banco:
            a,cuantos=rayos(pieza)
            banco[clave]=a
            total+=cuantos
        salida.extend(banco[clave])
    resultado[id]=base64.b64encode(salida).decode()
    registro[id]={'segmentos':len(segmentos),'vertices':len(salida),'media':sum(salida)/255/len(salida),'maximo':max(salida)/255}
    print(id,len(salida),round(registro[id]['media'],3),flush=True)
reg={'blender':bpy.app.version_string,'rayosPorPosicion':n,'rayosTotales':total,'piezasUnicas':len(banco),'radios_m':radio,'otros_m':.065,'modelos':registro}
(d/'horneado.json').write_text(json.dumps(reg,indent=2,ensure_ascii=False)+'\n')
(d.parents[2]/'PrototipoWeb/oclusionFiguras.json').write_text(json.dumps(resultado,ensure_ascii=False,separators=(',',':'))+'\n')
print(total,'rayos evaluados en',round(time.monotonic()-inicio,1),'s')
