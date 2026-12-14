"""Reproducir la variante F de Encuentro con nombre de producción.
La ejecución sin PUBLICAR=1 solo compara el contenido en una carpeta temporal.
"""
from pathlib import Path
import tempfile,hashlib,struct,sys,os
aqui=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(aqui))
import modelo_cubierta as T
from modelo_cubierta import json,bpy,taller
def leer(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def sha(d):return hashlib.sha256(d).hexdigest()
def extraer(d):
    assert d[:4]==b'glTF'
    i=20+struct.unpack_from('<I',d,12)[0]
    return json.loads(d[20:i]),d[i+8:]
archivo=aqui/'Anterior'
nom='Encuentro_ensayo'
ruta=aqui.parent
def previo(ext):
    base=archivo/('Encuentro.'+ext)
    return base if base.is_file() else ruta/(nom+'.'+ext)
def verificar():
    candidato='Esquina_clara'
    origen=(aqui/(candidato+'.glb')).read_bytes()
    cd=leer(aqui/'Control_F.json')
    uniones=leer(aqui/'Uniones.json')
    v=leer(aqui/'Visibilidad.json')
    assert uniones['F']['fuera_intervalo']==0
    assert uniones['F']['sha256'][candidato+'.glb']==sha(origen)
    assert v['F']['Encuentro']['sha256']==sha(origen)
    assert cd['esquina']['sha256'][candidato]==sha(origen)
    assert cd['techo']['interior_DGC']['sin_superficie']==0
    assert cd['techo']['comparacion_con_cuerpos_altos'][1]['mayores_025_m']==3
    assert cd['esquina']['triangulos_testero_8_sin_cambios']==10996
    assert cd['esquina']['franja_inferior']['area_sin_forma_opaca_m2']<.001
    assert cd['esquina']['aguja']['longitud_m']==.4
    assert v['A']['Encuentro']['sha256']==sha(previo('glb').read_bytes())
    for k in ['Carcel31F','Castillo29F']:
        path=ruta.parent/'Geometria'/'Planeamiento'/(k+'.glb')
        assert cd['esquina']['sha256'][k]==sha(path.read_bytes())
    meta=leer(previo('json'))
    assert meta['sobre_parte']==[542,747,748]and meta['sustituye_visual']==[]
    assert not meta['portal_parcial_en_glb'] and not meta.get('mobiliario')
    with tempfile.TemporaryDirectory() as salida:
        temp=Path(salida)
        taller.root=temp
        s,c=T.E.preparar_escena()
        M=T.grupo(True,True)
        M.name=nom
        M.finish(c)
        meta['malla']=M.export()
        T.aplicar_caliza(M,True,ruta)
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(temp/(nom+'.blend')),compress=True)
        glb=(temp/(nom+'.glb')).read_bytes()
        x,bb=extraer(origen)
        y,bn=extraer(glb)
        assert bb==bn
        assert x==json.loads(json.dumps(y).replace(nom,candidato))
        assert sha(bn)==uniones['binario_identico_D_F']
        meta['tramos'][0]['alcance']='Muro de fondo, esquina con reloj solar, dos paneles sin texto, hueco estrecho, farol y bajante. Alero y cubierta baja sobre 0542. Sin abrir tránsito.'
        meta.update(referencia=M.reference,sha256=sha(glb),requiere='Esquina25_ensayo y las masas base. Carcel y Castillo de la revisión F, sin duplicar la teja de 0542. Sin colisiones nuevas.',
           limites='Hipótesis de observación exterior en fechas diferentes. Faltan geometría de zonas ocultas, verificación de paneles y bajante, y control horario del reloj. Ver EsquinaCarcel/LEEME.md y Trigo7/LEEME.md.',
           material='Mampostería clara · Encuentro_ensayo. Enrasada en el fondo de 0542/30. UV métricas con periodo de 3 m, multiplicador lineal 1,12 y 8 mm de relieve de iluminación. V de Blender igual a Z local menos 80 m. El glTF utiliza 1 − V.',
           respaldo=dict(variante='F',control='EsquinaCarcel/Control_F.json, Visibilidad.json y Uniones.json',sha256_propuesta=sha(origen),
                         sha256_binario_glb=sha(bn),igualdad='Los datos binarios de la propuesta coinciden. En la cabecera JSON del GLB solo cambia el nombre.'))
        print(nom,sha(glb),meta['malla'],flush=True)
        if os.getenv('PUBLICAR')!='1':return
        archivo.mkdir(exist_ok=True)
        for ext in ['glb','blend','json']:
            if not (archivo/('Encuentro.'+ext)).is_file():
                (archivo/('Encuentro.'+ext)).write_bytes(previo(ext).read_bytes())
        (temp/(nom+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        for ext in ['blend','json','glb']:
            path=ruta/(nom+'.'+ext)
            with tempfile.NamedTemporaryFile(dir=ruta,suffix='.preparado',delete=False)as f:
                f.write((temp/path.name).read_bytes())
            Path(f.name).replace(path)
        print('Actualizada la variante F de Encuentro')
if __name__=='__main__':verificar()
