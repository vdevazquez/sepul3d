"""A pie de los portales, sin modificar el montaje. Misma luz y óptica para cada pareja."""
from pathlib import Path
import os,sys,json,hashlib,math
import bpy
from mathutils import Vector
sys.dont_write_bytecode=True
g=Path(__file__).resolve().parents[2]
carpeta=Path(__file__).resolve().parent
sys.path.insert(0,str(g))
from taller import setup,camera,read
from variantes import prefijos,normalizar,fuente
from Portales.Revision.angulos import agregar_h06
s,c,l=setup('Alfonso VI · cambio de rasante en el umbral')
s.cycles.samples=16;s.cycles.max_bounces=2
s.render.resolution_x=960;s.render.resolution_y=600
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.film_transparent=False
sel={'C95','Escorzo'}
destino=carpeta/'Vistas'
destino.mkdir(exist_ok=True)
def modelo(n):
 p=carpeta/'Control/Alfonso_H05.blend'
 with bpy.data.libraries.load(str(p),link=False)as (f,a):
    a.objects=[t for t in f.objects if t.startswith(prefijos(n))]
 info=read(p.with_suffix('.json'))
 for o in a.objects:
    assert o.type=='MESH';c.objects.link(o)
    o.name=normalizar(n,o.name)
 assert len(a.objects)==info['malla']['primitivas'],n
 print(n,len(a.objects))
modelo('Alfonso')
grid=read(g.parent/'Nube/suelo2025.json')
p556=read(carpeta/'Pie0556.json')
from Portales.Corral.rasante import base
# Corral, sin ninguna zona de suelo externa.
a=base(l,grid,[],(105,172,305,372));b=base(l,grid,[p556],(105,172,305,372))
cuadros={}
def cuadro(label,x,y,tx,ty,tz,f):
 tag=label.split(' · ')[0]
 if tag not in sel:return
 vi=[('Base',a),('Franja',b)]
 for etiqueta,terreno in vi:
    a.hide_render=True;b.hide_render=True
    terreno.hide_render=False
    a.hide_set(a.hide_render);b.hide_set(b.hide_render)
    bpy.context.view_layer.update()
    p=terreno.ray_cast(Vector((x,y,180)),Vector((0,0,-1)),distance=220)[1]
    v=(x,y,p.z+1.65);target=(tx,ty,tz)
    cam=camera(s,l,v,target,f)
    cam.name=tag+' '+etiqueta
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    hit,pt,_,_,obj,_=s.ray_cast(deps,cam.location,cam.rotation_euler.to_quaternion()@Vector((0,0,-1)),distance=120)
    name=tag+'_'+etiqueta
    r=dict(o=v,q=target,f=f,impacto=obj.name if hit else None,co=list(pt),dist_m=float((pt-cam.location).length))
    print(name,r,flush=True)
    assert hit and obj.name=='Alfonso_ensayo · Madera'
    ruta=destino/(name+'.png')
    s.render.filepath=str(ruta)
    bpy.ops.render.render(write_still=True)
    r.update(sha256=hashlib.sha256(ruta.read_bytes()).hexdigest())
    cuadros[name]=r
agregar_h06(cuadro)
cuadro('Escorzo',7.37,79.11,10.15,80.86,76.39,25.)
for tag in sel:
    assert cuadros[tag+'_Base']['co']==cuadros[tag+'_Franja']['co']
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
cuadros={'pares':cuadros,'portal':sha(carpeta/'Control/Alfonso_H05.blend'),'trama':sha(carpeta/'Pie0556.json'),
         'suelo':sha(g.parent/'Nube/suelo2025.json'),'blender':bpy.app.version_string,
         'nota':'Fotogramas del modelo aislado para revisar el encuentro del portal y el suelo. Sin la textura del firme ni el resto de edificios.'}
(carpeta/'Piloto.json').write_text(json.dumps(cuadros,ensure_ascii=False,indent=1)+'\n')
