"""Ensayo aislado de sillería y mampuesto sobre las mismas mallas del portal 1."""
from pathlib import Path
import math,sys,hashlib,json,os
import bpy,bmesh
from mathutils import Vector
D=Path(__file__).resolve().parent
G=D.parents[1]
salida=Path(os.getenv('FABRICA',D)).resolve()
sys.path[:0]=[str(D),str(G)]
sys.dont_write_bytecode=True
import taller
from paño import aplicar,leer,sha,coeficiente
from molduras import repertorio,posiciones,proyeccion,Counter
base=D.parent/'Portal1'/'Casa_del_Regidor'
anterior=leer(base.with_suffix('.json'))
for k in ('blend','glb'):assert sha(base.with_suffix('.'+k))==anterior['sha256_'+k]
bpy.ops.wm.open_mainfile(filepath=str(base.with_suffix('.blend')))
c=bpy.data.collections['01 · Modelo provisional']
previos={o.name.split(' · ')[1]:o for o in c.objects if o.name.startswith('Castillo_ensayo · ')}
assert len(previos)==9
ref='Estudio de los paños de la Plaza de España con las vistas de Jl FilpoC, 18/02/2025, CC BY-SA 4.0. Juntas y variedades estimadas sin trasladar la fotografía.'
M=taller.Model('Fabrica',previos['Piedra'].location,ref)
P=Vector((47.35,-20.64));T=Vector((3.34,9.36)).normalized();N=Vector((T.y,-T.x))
def local(p):
    q=p.xy-P
    return q.dot(T),q.dot(N),p.z
# 0540. Se separan los bloques completos con dorso en la reserva de las jambas
# y las molduras catalogadas por sus seis cotas. Se conservan placas y texto.
muro=previos['Piedra']
bm=bmesh.new();bm.from_mesh(muro.data)
bm.verts.index_update()
vistos=set();caras=set();perfil={};registro=repertorio()
for v in bm.verts:
    if v in vistos:continue
    visita={v}
    cola=[v]
    while cola:
        u=cola.pop()
        for e in u.link_edges:
            w=e.other_vert(u)
            if w not in visita:cola.append(w);visita.add(w)
    vistos.update(visita)
    if len(visita)!=8:continue
    puntos=[local(w.co+muro.location)for w in visita]
    x,y,z=zip(*puntos)
    k=posiciones(puntos)
    if k in registro:
        assert k not in perfil
        perfil[k]=registro[k]
        caras.update(w.index for w in visita)
    if abs(min(y)+.225)<.00001 and -.00301<=max(y)<=.00901:
        assert -.00001<=min(x) and max(x)<9.93811 and 77.25999<=min(z) and max(z)<=87.79001
        caras.update(w.index for w in visita)
bm.free()
assert len(caras)%8==0 and len(caras)>1400,len(caras)
assert perfil==registro,set(registro)-set(perfil)
piel=muro.copy();piel.data=muro.data.copy()
piel.name=piel.data.name='Castillo_ensayo · Sillería'
c.objects.link(piel)
piel.data.materials[0]=muro.active_material.copy()
previos['Sillería']=piel
for o in (muro,piel):
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.index_update()
    quitar=[p for p in bm.verts if (p.index in caras)==(o==muro)]
    bmesh.ops.delete(bm,geom=quitar,context='VERTS')
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(o.data);bm.free();o.data.update()
assert len(piel.data.vertices)==len(caras)
ficha={'portal':anterior['sha256_glb'],'referencia':ref,'bloques_0540':len(caras)//8-len(perfil),'molduras':dict(Counter(perfil.values())),
       'mapas':{},'sha256_fuentes':{k:sha(D/k) for k in ('paño.py','modelo.py','molduras.py','Observacion.json','Hiladas.json')}}
for k,cat in [('Sillería','Regidor'),('Mampostería','Torreones')]:
    d=salida/cat
    datos=leer(d/'Mapas.json')
    for f,h in datos['entradas'].items():assert sha(D/f)==h
    o=previos[k];m=o.data
    o['referencia']=o['referencia']+' · '+ref
    o['coordenadas_mamposteria']=datos['UV']
    o.active_material.name=datos['nombre']
    color=coeficiente(datos['coeficiente_color_sRGB'])
    o.active_material.diffuse_color=color
    for v in m.color_attributes['Cal'].data:v.color=color
    uv=m.uv_layers.active;uv.name='Desarrollo del paramento'
    w,h=datos['ancho_m'],datos['fondo_m']
    z0=datos['cota_inferior_m']
    if k=='Sillería':
        # Tras la separación se identifica cada grupo por conectividad, sin
        # depender del orden de los polígonos, las posiciones o las normales.
        bm=bmesh.new();bm.from_mesh(m);bm.verts.index_update();extras={};vistos=set()
        for v in bm.verts:
            if v in vistos:continue
            cola=[v];grupo={v}
            while cola:
                p=cola.pop()
                for e in p.link_edges:
                    u=e.other_vert(p)
                    if u not in grupo:grupo.add(u);cola.append(u)
            vistos.update(grupo)
            tip=perfil.get(posiciones([local(p.co+o.location)for p in grupo]))
            if tip:extras.update({v.index:tip for v in grupo})
        bm.free()
        assert len(extras)==8*len(perfil)
        for f in m.polygons:
            tipo=extras.get(f.vertices[0])
            if tipo:
                xyz=[local(m.vertices[n].co+o.location)for n in f.vertices]
                for j,p in zip(f.loop_indices,proyeccion(tipo,xyz,w,h)):uv.data[j].uv=p
                continue
            costado=abs(f.normal.xy.dot(T))>.99
            tapa=abs(f.normal.z)>.99
            for j in f.loop_indices:
                p=m.vertices[m.loops[j].vertex_index]
                x,y,z=local(p.co+o.location)
                # Retornos sin estirar la textura hasta una línea. Se doblan hacia
                # el interior del mapa en el extremo correspondiente.
                if costado:x+=math.copysign(.009-y,w*.5-x)
                if tapa:z+=math.copysign(.009-y,z0+h*.5-z)
                u,v=x/w,(z-z0)/h
                assert -.000001<=u<=1.000001 and -.000001<=v<=1.000001
                uv.data[j].uv=(min(1,max(0,u)),min(1,max(0,v)))
    else:
        for a in uv.data:
            u,v=a.uv
            a.uv=(u/w,1-(1-v)/h)
    m.update()
    aplicar(o,d,salida)
    ficha['mapas'][k]={'nombre':datos['nombre'],'directorio':cat,'coeficiente_lineal':color,
         'sha256_ficha':sha(d/'Mapas.json'),'vertices':len(m.vertices),'esquinas_uv':len(uv.data)}
for im in list(bpy.data.images):
    if im.name.startswith('Caliza_')and not im.users:bpy.data.images.remove(im)
    elif im.name.startswith('Enrasada_')and im.packed_file:
        path=G.parent/'Luz/Caliza'/im.name
        im.filepath_raw='//'+Path(os.path.relpath(path,salida)).as_posix()
        assert sha(path)==hashlib.sha256(im.packed_file.data).hexdigest()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(salida/'Fabrica.blend'),compress=True,relative_remap=False)
# El GLB mantiene el coeficiente RGB en Cal. Los motores aplican una sola
# vez las texturas externas, a partir de sus fichas.
for k in ('Mampostería','Mampostería clara','Sillería'):
    m=previos[k].active_material
    ns=m.node_tree.nodes
    for nodo in list(ns):
        if nodo.type not in ('OUTPUT_MATERIAL','BSDF_PRINCIPLED','VERTEX_COLOR'):ns.remove(nodo)
    attr=next(q for q in ns if q.type=='VERTEX_COLOR')
    bsdf=next(q for q in ns if q.type=='BSDF_PRINCIPLED')
    m.node_tree.links.new(attr.outputs['Color'],bsdf.inputs['Base Color'])
M.objs=list(previos.values());taller.root=salida
ficha['malla']=M.export()
ficha['sha256_glb']=sha(salida/'Fabrica.glb')
ficha['sha256_blend']=sha(salida/'Fabrica.blend')
assert ficha['malla']['triangulos']==anterior['malla']['triangulos'] and ficha['malla']['primitivas']==10
(salida/'Fabrica.json').write_text(json.dumps(ficha,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Resultado',ficha['bloques_0540'],ficha['malla'],ficha['sha256_glb'])
