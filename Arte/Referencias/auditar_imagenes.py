"""Inventario de bibliotecas de imágenes en los archivos de Referencias.
Ejecutar con blender -b -t 1 --python-exit-code 1 --python auditar_imagenes.py
No se abre la escena ni se ejecutan sus textos o controladores.
"""
from pathlib import Path
import bpy,json,hashlib
raiz=Path(__file__).resolve().parent
sha=lambda data:hashlib.sha256(data).hexdigest()
sitios=[raiz.parent/'Luz/Caliza',raiz.parent/'Geometria/Planeamiento/Control']
registro={sha(p.read_bytes()):p.name for carpeta in sitios for p in carpeta.glob('*.png')}
bpy.ops.wm.read_factory_settings(use_empty=True)
salida=[]
for p in sorted(raiz.rglob('*.blend')):
    with bpy.data.libraries.load(str(p),link=False)as(a,b):
        b.images=list(a.images)
        recuento={k:len(getattr(a,k,[]))for k in ['images','sounds','movieclips','texts','fonts']}
    fichas=[]
    for im in b.images:
        assert im
        if im.type in ['RENDER_RESULT','COMPOSITING']:continue
        packed=im.packed_file
        h=sha(packed.data)if packed else None
        fichas.append(dict(nombre=Path(im.filepath).name,empaquetada=bool(packed),sha256=h,origen_conocido=registro.get(h)))
        bpy.data.images.remove(im)
    salida.append(dict(archivo=str(p.relative_to(raiz)),sha256=sha(p.read_bytes()),recursos=recuento,imagenes=fichas))
imagenes=[f for q in salida for f in q['imagenes']]
otro=[i for i in imagenes if not i['origen_conocido']]
info=dict(alcance='Arte/Referencias, bibliotecas de cada blend. Se comprueba por SHA-256 cada imagen empaquetada contra los mapas de material del taller. Los renders se excluyen.',
          blender=bpy.app.version_string,n_archivos=len(salida),n_imagenes=len(imagenes),sin_correspondencia=len(otro),
          modelos=salida)
print(len(salida),len(imagenes),len(otro),sorted(set(f['nombre'] for f in imagenes)))
assert not otro,otro
assert not any(v for q in salida for k,v in q['recursos'].items()if k!='images')
(raiz/'Inventario_Imagenes.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
