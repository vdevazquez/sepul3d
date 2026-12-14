"""Reabre las escenas. Comprueba capas propias, UV y cámaras sin escribir el .blend."""
import bpy,bmesh,json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
resultados={}
for nombre in sorted(p.name.replace('_ensayo.blend','') for p in root.glob('*_ensayo.blend')):
    base=root/(nombre+'_ensayo')
    bpy.ops.wm.open_mainfile(filepath=str(base.with_suffix('.blend')))
    escena=bpy.context.scene
    elementos=list(bpy.data.collections['01 · Modelo provisional'].objects)
    assert escena.unit_settings.system=='METRIC'
    assert escena.unit_settings.scale_length==1
    tris=0
    for ob in elementos:
        mesh=ob.data
        assert mesh.color_attributes.get('Cal') and mesh.uv_layers.get('Escala métrica')
        bm=bmesh.new()
        bm.from_mesh(mesh)
        assert all(e.is_manifold for e in bm.edges)
        assert all(f.calc_area()>1.e-10 for f in bm.faces)
        bm.free()
        mesh.calc_loop_triangles()
        tris+=len(mesh.loop_triangles)
    meta=json.loads(base.with_suffix('.json').read_text(encoding='utf-8'))
    assert meta['malla']['triangulos']==tris
    assert meta['malla']['primitivas']==len(elementos)
    camaras=[o for o in escena.objects if o.type=='CAMERA']
    esperadas={'Fernan12':5,'Fondo':1,'Ladera':1,'Curva':4,'Peana':4}
    assert len(camaras)==esperadas.get(nombre,3),(nombre,len(camaras))
    resultados[nombre]={'triangulos':tris,'materiales':len(elementos),'camaras':len(camaras),'mallas_cerradas':True,'uv':True,'colores_vertice':True,'unidades_m':1}
resultados['Blender']=bpy.app.version_string
print(resultados)
(root/'control_blender.json').write_text(json.dumps(resultados,indent=2,ensure_ascii=False),encoding='utf-8')
