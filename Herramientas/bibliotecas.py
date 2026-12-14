"""Audita las escenas guardadas sin abrir archivos ni ejecutar controladores.
blender -b -t 1 --factory-startup --disable-autoexec --python-exit-code 1 -P Herramientas/bibliotecas.py
"""
from pathlib import Path
import hashlib,json,bpy
B=Path(__file__).resolve().parents[1]
def rel(f):return f.relative_to(B).as_posix()
def firma(data):return hashlib.sha256(data).hexdigest()
productos=[
    'BaseOriginal/Base_Sepulveda/PNOA.jpg',
    'Arte/Geometria/Barbacana/Muro/*.png','Arte/Geometria/Planeamiento/Control/*.png',
    'Arte/Luz/Caliza/*.png','Arte/Luz/Calzadas/*.png','Arte/Trigo/Firme/*.png',
    'Arte/Geometria/Jardin/*.png','Arte/Plaza/*.png','Arte/Precision/Fueros/Tono/*.png',
    'Arte/Subida/Frentes/Bordes/Pavimento/*.png','Arte/Calzada/*.png']
mapas={firma(f.read_bytes()):rel(f) for s in productos for f in sorted(B.glob(s))}
mapas['5f9b71ab2b937e4ec8ef3e1a1dbd91d98d59cf8e6b2de359f6f1719323090471']='Arte/Subida/Frentes/Bordes/Copas/Curva/intercambio.py'
# En los estudios se admiten las notas de modelado ya leídas y las fuentes
# DejaVu de Perfil_2 con su propio aviso. Otra versión requiere revisión.
anexos={
    'b7d87de62b7183ca6a579bbae689e84d4b2608b8d2119b33c4bea4131cb36ea6':'Montura',
    'bf4aab602253c69304e29c39f9f9029c6d0310df5f0ab355daef58b6287ffe15':'Control de accesos',
    '6a4be6cbed1d5b3c7008b6968f4d1974af7fb041afa7243a3693d944dded7564':'Contención oriental',
    '72d37aeb165ea171421f0cdae09e20f80d4a5303018be6abeb15ac77d40220a2':'Licencia DejaVu',
    '57f73e11f51999432bf7ab22ce55b6f945d5eca1bf824404cfa9ec2e3718c84e':'DejaVu Sans',
    'a4c5bc453ca281d90ea079e596da7ae0dfeb5777497c29ec254e76d97ff6f890':'DejaVu Sans Bold'}
blends=[B/'BaseOriginal/Base_Sepulveda/Sepulveda.blend']+sorted((B/'Arte').rglob('*.blend'))
salida=[]
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in blends:
    if set(f.parts)&{'tmp','Temporal','Privado','Originales'}:continue
    with bpy.data.libraries.load(str(f),link=False) as (src,dst):
        dst.images=list(src.images)
        dst.texts=list(src.texts)
        dst.fonts=list(src.fonts)
        otros={c:len(getattr(src,c,[])) for c in ['sounds','movieclips'] if getattr(src,c,[])}
    notas=[]
    for t in dst.texts:
        h=firma(t.as_string().encode('utf-8'))
        notas.append(dict(origen=anexos.get(h),sha256=h))
        bpy.data.texts.remove(t)
    for ft in dst.fonts:
        if ft.filepath=='<builtin>':continue
        h=firma(ft.packed_file.data) if ft.packed_file else None
        notas.append(dict(origen=anexos.get(h),sha256=h))
    lista=[]
    for im in dst.images:
        if im.type not in ['RENDER_RESULT','COMPOSITING']:
            h=firma(im.packed_file.data) if im.packed_file else None
            lista.append(dict(nombre=Path(im.filepath).name,sha256=h,origen=mapas.get(h)))
        bpy.data.images.remove(im)
    salida.append(dict(fichero=rel(f),sha256=firma(f.read_bytes()),imagenes=lista,otros=otros,anexos=notas))
fallos=[v['fichero'] for v in salida if v['otros'] or any(not m['origen'] for m in v['imagenes']+v['anexos'])]
informe=dict(blender=bpy.app.version_string,archivos=len(salida),imagenes=sum(len(v['imagenes']) for v in salida),revisar=fallos,bibliotecas=salida)
(B/'Blender').mkdir(exist_ok=True)
(B/'Blender/Recursos.json').write_text(json.dumps(informe,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(len(salida),informe['imagenes'],len(fallos),'a revisar')
assert not fallos,fallos
