"""Blender 4.3+, ejecutado en modo -b sobre una COPIA de la base original.
Salida local ENU, metros. Nunca llama a guardar en el archivo de entrada.
"""
import bpy
import json
import struct
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT/'Content'/'Datos'
DEST.mkdir(exist_ok=True, parents=True)
partes = sorted((o for o in bpy.context.scene.objects if o.name.startswith('Parte_')),key=lambda o:o.name)
assert len(partes) == 1123
assert bpy.context.scene.unit_settings.scale_length == 1
ground=bpy.data.objects['Relieve 5 m']
azogue=ROOT/'Arte'/'Geometria'/'azogue_tri.json'
with (DEST/'Maqueta.spl').open('wb') as stream:
    def write(fmt,*args):
        stream.write(struct.pack('<'+fmt,*args))
    write('4sII','SPL1'.encode(),len(partes)+1+int(azogue.exists()),0)
    def block(idx,vertices,faces):
        write('iII',idx,len(vertices),len(faces))
        for xyz in vertices: write('3f',*xyz)
        for tri in faces: write('3I',*tri)
    for i,ob in enumerate([ground]+partes,-1):
        if i >= 0: assert ob.name.startswith(f'Parte_{i:04d} ')
        m = ob.data
        m.calc_loop_triangles()
        verts = [ob.matrix_world @ v.co for v in m.vertices]
        faces = [t.vertices[:] for t in m.loop_triangles]
        if i == -1:
            assert len(verts) == 90000
            assert tuple(verts[0][:2]) == (-747.5,747.5)
            assert all((verts[j]-verts[k]).cross(verts[l]-verts[k]).z>0 for k,j,l in faces)
        block(i,verts,faces)
    # La hipótesis de hueco es otra sección y no puede sustituir la original al exportar.
    if azogue.exists():
        triangles=json.loads(azogue.read_text(encoding="utf-8"))
        block(-2, [v for t in triangles for v in t],[(3*i,3*i+1,3*i+2) for i in range(len(triangles))])
print('Escrito', DEST/'Maqueta.spl', 'con',len(partes),'partes y laboratorio',azogue.exists())
