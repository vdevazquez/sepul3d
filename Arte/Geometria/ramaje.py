"""Adjuntar al piloto la capa visual de vegetación reconstruida en el codo de la Subida."""
from pathlib import Path
import bpy,hashlib,json
root=Path(__file__).resolve().parent
ubicacion=root.parent/'Subida'/'Frentes'/'Bordes'/'Copas'/'Curva'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def control(s):
    d=json.loads((ubicacion/'Intercambio.json').read_text(encoding="utf-8"))
    co=s.collection.children['Ramaje']
    fuente=ubicacion/'Ramaje.blend'
    assert sha(fuente)==d['blend_sha256']
    assert sha(ubicacion/'Ramaje.json')==d['fuentes']['Ramaje.json']==co['datos']
    assert sha(ubicacion/'ramaje.js')==d['fuentes']['ramaje.js']==co['modulo']
    assert len(co.objects)==len(d['blend'])==3
    for k,j in d['blend'].items():
        o=co.objects['Ramaje · '+k]
        assert len(o.data.vertices)==j['vertices'] and len(o.data.polygons)==j['triangulos']
        assert o.visible_shadow==j['sombra'] and not o.library and not o.data.library
        assert list(o.users_scene)==[s]
    im=bpy.data.images['Ramaje · Máscara y nervaduras procedimentales']
    assert im.packed_file and list(im.size)==[256,256]
    return dict(escena=s.name,coleccion=co.name,modelo=fuente.relative_to(root.parents[1]).as_posix(),
                sha256_blend=d['blend_sha256'],sha256_fuentes=d['fuentes'],mallas=d['blend'],
                vertices=sum(v['vertices']for v in d['blend'].values()),triangulos=sum(v['triangulos']for v in d['blend'].values()),
                mascara_rgba_incrustada_px=list(im.size),nota='Representación interpretativa de copa y ramaje, sin colisión. Se excluye al medir frentes en Presencia y en Atlas.')
def integrar(s):
    assert s.name.startswith('03 ·') and 'Ramaje' not in s.collection.children
    with bpy.data.libraries.load(str(ubicacion/'Ramaje.blend'),link=False)as (src,dst):
        assert 'Ramaje' in src.collections
        dst.collections=['Ramaje']
    co=dst.collections[0]
    s.collection.children.link(co)
    bpy.context.view_layer.update()
    informe=control(s)
    (root/'control_ramaje.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return informe
def agregar_margen(s):
    lugar=root.parent/'Subida'/'Ladera'
    lote='Ramaje Margen'
    registro=json.loads((lugar/'Intercambio.json').read_text(encoding="utf-8"))
    path=lugar/'Ramaje.blend'
    assert sha(path)==registro['blend_sha256']
    assert all(sha(lugar/q)==h for q,h in registro['fuentes'].items())
    assert lote not in s.collection.children
    with bpy.data.libraries.load(str(path),link=False)as (src,dst):
        assert lote in src.collections,src.collections
        dst.collections=[lote]
    co=dst.collections[0]
    s.collection.children.link(co)
    bpy.context.view_layer.update()
    assert len(co.objects)==len(registro['blend'])==3
    for k,j in registro['blend'].items():
        o=co.objects[lote+' · '+k]
        assert len(o.data.vertices)==j['vertices'] and len(o.data.polygons)==j['triangulos']
        assert o.visible_shadow==j['sombra'] and not o.library and not o.data.library
        assert list(o.users_scene)==[s]
    im=bpy.data.images[lote+' · Máscara y nervaduras procedimentales']
    assert im.packed_file and list(im.size)==[256,256]
    informe=dict(escena=s.name,coleccion=co.name,modelo=path.relative_to(root.parents[1]).as_posix(),
                sha256_blend=sha(path),sha256_fuentes=registro['fuentes'],mallas=registro['blend'],
                vertices=sum(v['vertices']for v in registro['blend'].values()),triangulos=sum(v['triangulos']for v in registro['blend'].values()),
                mascara_rgba_incrustada_px=list(im.size),nota='Vegetación de ensayo por encima del muro. Sin colisión.')
    (root/'control_ramaje_margen.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return informe
if __name__=='__main__':
    estudio=root/'Estudio_Sepulveda.blend'
    assert Path(bpy.data.filepath).resolve()==estudio
    s=next(e for e in bpy.data.scenes if e.name.startswith('03 ·'))
    bpy.context.window.scene=s
    if 'Ramaje' not in s.collection.children:
        informe=integrar(s)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(estudio),compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(estudio))
        s=next(e for e in bpy.data.scenes if e.name.startswith('03 ·'))
        assert informe==control(s)
    print(control(s))
