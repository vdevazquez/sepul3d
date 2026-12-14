"""Comprueba la conservación binaria de la malla anterior y acota la variante B6. El modo --b1 verifica la versión integrada de B1.
Se admite como argumento una ruta externa al GLB de control. Python 3 y NumPy.
"""
from pathlib import Path
import numpy as np
import struct
import hashlib
import json
import sys
import math

p=Path(__file__).resolve().parent
geom=p.parent
read=lambda f:json.loads(f.read_text(encoding="utf-8"))
sums=read(p/'Control_B6.json')
b6=read(p/'Barbacana6.json')
def load(path,target):
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==target,(path,target)
    magic,version,size,l,kind=struct.unpack_from('<4sIII4s',data,0)
    assert (magic,version,size,kind)==(b'glTF',2,len(data),b'JSON')
    info=json.loads(data[20:20+l])
    assert data[24+l:28+l]==b'BIN\0'
    buf=data[28+l:]
    def array(i):
        a=info['accessors'][i]
        b=info['bufferViews'][a['bufferView']]
        n={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}[a['type']]
        t={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        assert 'byteStride' not in b
        return np.frombuffer(buf,dtype=t,count=n*a['count'],offset=a.get('byteOffset',0)+b.get('byteOffset',0)).reshape(-1,n)
    groups={}
    for node in info['nodes']:
        assert set(node).isdisjoint({'rotation','scale','matrix','children'})
        mesh=info['meshes'][node['mesh']]
        assert len(mesh['primitives'])==1
        pr=mesh['primitives'][0]
        attrs={k:array(i) for k,i in pr['attributes'].items()}
        assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','COLOR_0'}
        assert all(v.dtype==np.dtype('<f4') and np.all(np.isfinite(v)) for v in attrs.values())
        attrs['indices']=array(pr['indices']).reshape(-1,3)
        assert np.max(attrs['indices'])<len(attrs['POSITION'])
        groups[node['name']]=(attrs,node['translation'],info['materials'][pr['material']])
    return groups

modo1='--b1' in sys.argv
if modo1:b6=read(p/'Barbacana1.json')
arg=[v for v in sys.argv[1:]if v!='--b1']
src=Path(arg[0]) if arg else geom/'Barbacana'/'Control.glb'
origen=b6['sha256_origen']['Barbacana_ensayo.glb']if modo1 else b6['sha256_origen']
original=load(src,origen)
candidate=load(geom/'Barbacana_ensayo.glb' if modo1 else p/'Barbacana6.glb',b6['sha256_variante'])
assert original.keys()==candidate.keys()
assert len(original)==6
extra=[]
conserved=0
report={}
for key,(attrs,tr,mtl) in original.items():
    new,t,m=candidate[key]
    assert tr==t and mtl==m
    for name,q in attrs.items():
        assert q.tobytes()==new[name][:len(q)].tobytes(),(key,name)
    ids=new['indices'][len(attrs['indices']):]
    conserved+=len(attrs['indices'])
    report[key]={'triangulos_originales':len(attrs['indices']),'nuevos':len(ids)}
    if len(ids):
        assert np.min(ids)>=len(attrs['POSITION'])
        assert np.max(np.abs(np.linalg.norm(new['NORMAL'][ids],axis=2)-1.0))<1e-5
        world=new['POSITION'][ids]+np.asarray(t)
        extra.append(world[:,:,[0,2,1]]*[1,-1,1])

faces=np.concatenate(extra)
assert len(faces)==(1628 if modo1 else 156) and conserved==55816
xyz=faces.reshape(-1,3)
areas=np.linalg.norm(np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0]),axis=1)*.5
assert np.min(areas)>1e-7
a,b=np.array([[43.41,5.76],[41.16,9.05]]if modo1 else [[35.37,25.75],[40.36,19.96]])
u=(b-a)/np.linalg.norm(b-a)
n=np.array([u[1],-u[0]])
range_u=(xyz[:,:2]-a)@u
range_n=(xyz[:,:2]-a)@n
bounds=lambda q:[round(float(np.min(q)),6),round(float(np.max(q)),6)]
if modo1:
    assert -.00002<np.min(range_u) and np.max(range_u)<2.271
    assert -.009<np.min(range_n) and np.max(range_n)<.182
    assert 76.96<np.min(xyz[:,2]) and np.max(xyz[:,2])<85.50
else:
    assert 5.297<np.min(range_u) and np.max(range_u)<6.783
    assert 0<np.min(range_n) and np.max(range_n)<.102
    assert 76.4<np.min(xyz[:,2]) and np.max(xyz[:,2])<79.046
via=next(item for item in read(geom.parents[1]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json') if item[-1]=='32451172')
# Cota inferior de separación al itinerario, usando la envolvente rectangular
# de todas las caras nuevas. El mínimo no sustituye una prueba dinámica.
p0=np.array([a+u*i+n*j for i in bounds(range_u) for j in bounds(range_n)])
dmin=math.inf
for x,y in zip(np.array(via[2][:-1]),np.array(via[2][1:])):
    v=(y-x)/np.linalg.norm(y-x)
    unit=np.array([-v[1],v[0]])
    # Separación de dos convexos por intervalos sobre sus normales.
    limits=[]
    for ax in [n,u,unit,v]:
        p1=p0@ax
        p2=np.array([x,y])@ax
        limits.append(max(p1.min()-p2.max(),p2.min()-p1.max(),0))
    dmin=min(dmin,max(limits))
assert dmin>(.8 if modo1 else 2)
out={'sha256_control':origen,'sha256_candidata':b6['sha256_variante'],
     'comprobacion':'Coincidencia byte a byte de coordenadas, normales, color, UV e índices preexistentes en cada grupo. Mismos materiales y traslaciones. Sin caras nuevas enlazadas a vértices previos.',
     'conservados':conserved,'anadidos':len(faces),'materiales':report,
     'vertices_añadidos':sum(len(v[0]['POSITION'])-len(original[k][0]['POSITION']) for k,v in candidate.items()),
     'extension_sobre_frente_m':bounds(range_u),'saliente_m':bounds(range_n),'z_local_m':bounds(xyz[:,2]),
     'area_min_triangulo_m2':round(float(np.min(areas)),10),
     'limite_inferior_distancia_a_eje_m':math.floor(float(dmin)*1000)/1000,
     'eje':'OSM 32451172 del adjunto. Mínima separación de proyecciones sobre normales y tangentes de cada tramo frente a la envolvente rectangular de cada adición. No acredita la holgura fuera del eje ni el estado de la vía.'}
(p/('Verificacion_B1.json'if modo1 else 'Verificacion_B6.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,indent=2))
