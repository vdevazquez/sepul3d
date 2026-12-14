"""Flanco de la parte oriental del Teatro, contrastado con el vuelo de septiembre de 2025.
La envolvente respeta la huella de la parte 0537 y sustituye su volumen de una planta.
"""
from pathlib import Path
import sys,hashlib
import bpy
import json
from mathutils import Vector
out=Path(__file__).resolve().parent
geom=out.parent
sys.path.insert(0,str(geom))
sys.dont_write_bytecode=True
import taller
from taller import Model,setup,camera,floor2025,col,read,scale
from Castillo.mamposteria import aplicar
data=read(out/'Control_537.json')
shape=read(out/'Faldon_537.json')
s,c,l=setup('Barbacana · encuentro del Teatro con el 3')
s.render.resolution_x=1024
s.render.resolution_y=1180
model=Model('Ala537_ensayo',(37.,7.,79.),'Fernán González 4. Flanco sobre Barbacana. DGC 40227, geometría propia sobre huella de la parte 0537 y cubierta LiDAR 13/09/2025. Alzado alto observado en la vista exterior de Barbacana 3 de abril de 2015.')
model.envelope(shape,shape['base'],col('c5b9a2'),col('936a51'))
# Se conserva la parte baja neutra. Solo la parte alta del paño 2 aparece en
# la vista del nº 3, con el alero y la fábrica del muro. No se asignan huecos.
ring=[Vector(a)for a in data['anillo']]
A,B=ring[2:4]
T=(B-A).normalized()
N=Vector((-T.y,T.x))
length=(B-A).length
def at(v):
    u,d,h=v
    return Vector((*(A+T*u+N*d),h))
# El alero sigue el contorno efectivo de la malla, incluido el corte de las dos pendientes.
border=[]
for x,y,z in shape['puntos']:
    delta=Vector((x,y))-A
    if abs(delta.dot(N))<.00005 and -.00005<=delta.dot(T)<=length+.00005:
        border.append((delta.dot(T),z))
border=sorted(border)
assert len(border)>4 and abs(border[0][0])<.00005 and abs(border[-1][0]-length)<.00005
model.map=at
tone=col('c7b9a0')
# La trasera alta de 0533 sube de 85,96 a 86,53 m en el encuentro con el lindero.
# La pantalla queda ligeramente enterrada y cerrada contra la del nº 3.
outline=[(0.,86.23),(length,85.73)]+[(u,z-.12)for u,z in border[::-1]]
model.plate(outline,-.016,.031,tone,'Mampostería')
# Contraste de silueta. Cubre la estrecha franja del remate oscuro de la fotografía,
# sin adjudicar tamaños constructivos ni asegurar que se trate de un canalón.
for (u,z),(U,Z) in zip(border,border[1:]):
    model.plate([(u,z-.17),(U,Z-.17),(U,Z-.042),(u,z-.042)],-.013,.147,col('6f5844'),'Teja')
# La esquina de mampostería tiene piezas más claras y continuas en el extremo
# oriental de la vista. Modulación ilustrativa, sin inferir un despiece real.
for j in range(14):
    u=length-(.246 if j%2 else .341)
    z=85.929+j*.381
    model.box(u,length-.002,.026,.057,z+.004,z+.374,scale(col('ccbda3'),model.r.uniform(.90,1.04)),'Piedra')
floor2025(s,l,(37,8),12)
camera(s,l,(45.14,20.87,78.05),(39.61,11.91,85.492),20)
model.finish(c)
name='Ala537_ensayo'
model.name=name
taller.root=geom
sizes=model.export()
for obj in model.objs:aplicar(obj)
for im in bpy.data.images:
    if im.name.startswith('Caliza_') and im.packed_file:
        im.filepath_raw='//../Luz/Caliza/'+im.name
info={'origen':'EPSG:25830 trasladado. Blender (E − 437250, N − 4572050, cota − 900), glTF (x,z,−y).',
   'referencia':model.reference,'creditos':data['creditos'],'sustituye_visual':[537],'sobre_parte':[],
   'control':'Planeamiento/Control_537.json','forma':'Planeamiento/Faldon_537.json','tramos':[{'tramo':'F0537-00-002','alcance':'Medianera expuesta sobre el alero de 0533. Se conserva la lectura de la banda alta de mampostería. Se deja sin interpretar el paño inferior y el lateral.'}],
   'malla':sizes,'sha256_glb':hashlib.sha256((geom/(name+'.glb')).read_bytes()).hexdigest(),
   'estado':'Ensayo sobre la huella original. Caras bajas neutras. La posible banda de la fábrica vecina de 0539 queda sin prolongar. No integra vano, dintel, acceso, instalación ni paso.',
   'colision':'Huella DGC sin cambios. Base de oclusión en z local 76,418 m. Cubierta en z local entre 91,58 y 94,20 m. Remate inferior de teja a 91,41 m.'}
(geom/(name+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(geom/(name+'.blend')),compress=True)
