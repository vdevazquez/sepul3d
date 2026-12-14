"""Blender 4.3. Solo guarda la propuesta aislada. Se adjunta en el .blend una copia del edificio base."""
from pathlib import Path
import sys
base=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(base),str(base.parents[1]/'Geometria')]
import taller,aporte
taller.root=base
from taller import *
s,c,l=setup('0551 · cinco paños de cubierta en estudio')
M=Model('Sobre0551',(34.7,-45.3,77.2),'Estudio adicional de la parte 0551. IGN LiDAR 13/09/2025 y ortofotos PNOA 2023 y 2025, CC BY 4.0 scne.es. DGC 40227. Véase Lucernarios/LEEME.md.')
p=list(map(Vector,parts[551][1][0]))
A=p[2];t=(p[1]-A).normalized();n=Vector((-t.y,t.x))
def marco(v):
    x,y,z=v
    return Vector((*(A+x*t+y*n),77.2+z))
M.map=marco
def F(x,y):return -.0004*x+.5142*y+84.9156-77.2
aporte.agregar(M,F,col)
cab=bpy.data.collections.new('03 · 0551 de referencia · excluido del GLB')
s.collection.children.link(cab)
with bpy.data.libraries.load(str(base/'Anterior/Trigo.blend'),link=False) as (a,b):
    b.objects=[v for v in a.objects if v.startswith('Trigo_ensayo')]
assert len(b.objects)==7
for o in b.objects:cab.objects.link(o)
cam=camera(s,l,marco((11.67,-9.5,17.4)),marco((7.3,2.4,8.71)),30)
cam.name='Faldón hacia la plaza'
s.render.resolution_x=1280;s.render.resolution_y=800
bpy.context.view_layer.update()
write(s,M,dict(estado='Estudio separado, pendiente de aprobación. La copia del 0551 en la colección 03 no se exporta.',origen='EPSG 25830. Blender (E−437250,N−4572050,H−900). GLB (X,Z,−Y).',credito=M.reference,geometria=read(base/'Ajuste.json')['propuesta'],colision='Sin cambios en planta ni terreno. Sin malla de colisión propia.'))
