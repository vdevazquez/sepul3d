"""Verifica en escena la identidad geométrica con las dos láminas de PLANO 10."""
from pathlib import Path
import math,sys,hashlib,json
import bpy
import numpy as np
from mathutils import Vector

D=Path(__file__).resolve().parent
G=D.parent
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
def sha(f):
    m=hashlib.sha256()
    with Path(f).open('rb') as archivo:
        for bloque in iter(lambda:archivo.read(1024*1024),b''):m.update(bloque)
    return m.hexdigest()
def leer(f):return json.loads(Path(f).read_text(encoding='utf-8'))
def firma(m):
    xyz=np.array([p.co[:]for p in m.vertices])
    f=np.array([p.vertices[:]for p in m.polygons])
    t=m.color_attributes.get('Tinte')
    return dict(malla=hashlib.sha256(xyz.tobytes()+f.tobytes()).hexdigest(),
        tinte=hashlib.sha256(np.array([a.color[:]for a in t.data]).tobytes()).hexdigest()if t else None)
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
bpy.context.view_layer.update()
base=leer(D/'Control_T02.json')
comp=leer(D/'Control_BA01.json')
assert all(base[k]==comp[k]for k in ('mallas','camaras','base'))
montaje=leer(G/'control_montaje.json')
opticas=leer(G/'Opticas.json')
archivos=['reapertura.py','Control_T02.json','Control_BA01.json','../control_montaje.json','../Opticas.json']
datos={'sha256':{k:sha(D/k)for k in archivos},'estudio':sha(bpy.data.filepath),'base':base['base'],
    'metodo':'Igualdad binaria de posiciones de vértice, listas de índices y Tinte al reabrir el montaje posterior al cambio. Las dos láminas tienen transformación identidad. Se comprueba cada cámara en origen, vector frontal y focal. El material y las UV se contrastan con control_montaje.json.',
    'mallas':{},'camaras':{}}
for z,c in [('T02',base),('BA01',comp)]:
    o,=[q for q in s.objects if q.name.startswith('Apariencia · '+z+' ·')]
    assert o.matrix_world.is_identity
    h=firma(o.data)
    assert h==base['mallas'][z]
    assert c['control']==montaje[z]
    datos['mallas'][z]=h
for k,t in base['camaras'].items():
    o=s.objects[opticas[k]['nombre']]
    frente=o.matrix_world.to_3x3()@Vector((0.,0.,-1.))
    h=dict(xyz=list(o.location),frente=list(frente),focal=o.data.lens)
    assert h==t
    datos['camaras'][k]=h
(D/'Reapertura.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Igualdad comprobada en T02 y BA01 y las cuatro cámaras',flush=True)
