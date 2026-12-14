"""Repite el archivo A de los tres paños. Conserva intactos los modelos publicados."""
from pathlib import Path
import tempfile,hashlib,struct,sys
aqui=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(aqui))
from modelo import Model,preparar_escena,taller,trigo7,trigo8,json,bpy
def leer(n):return json.loads((aqui/(n+'.json')).read_text(encoding='utf-8'))
def fuente(n):return (aqui/(n+'.glb')).read_bytes()
def sha(d):return hashlib.sha256(d).hexdigest()
def extraer(d):
    assert d[:4]==b'glTF'
    i=20+struct.unpack_from('<I',d,12)[0]
    return json.loads(d[20:i]),d[i+8:]
original='Encuentro_Trigo7'
nombre='Encuentro_ensayo'
meta=leer(original)
control=sha(fuente(original))
assert not meta['portal_parcial_en_glb']
assert leer('Esquinas')['sha256']==leer('Contacto')['sha256']==leer('Medidas')['huellas_sha256'][original]==leer('Presencia_local')['sha256_glb_de_prueba']==control
assert leer('Esquinas')['sin_frente']==0
assert all(leer('Contacto')[k]['area_sin_forma_opaca_m2']<.001 for k in ('T7','T8'))
with tempfile.TemporaryDirectory() as salida:
    temp=Path(salida)
    taller.root=temp
    s,c=preparar_escena()
    M=Model(nombre,(41,-33,80),meta['referencia'])
    trigo7(M);trigo8(M)
    M.finish(c)
    meta['malla']=M.export()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(temp/(nombre+'.blend')),compress=True)
    glb=(temp/(nombre+'.glb')).read_bytes()
    x,bb=extraer(fuente(original))
    y,bn=extraer(glb)
    assert bb==bn
    assert x==json.loads(json.dumps(y).replace(nombre,original))
    meta.update(sector='Plaza del Trigo · giro hacia la Plaza de España y testero meridional de Trigo 8',
       tramos=[dict(tramo='F0542-00-030',ancho_m=6.984,alcance='Retorno de piedra, farol, bajante, esquina y alero. Sin apertura de la hipótesis de portal.'),
               dict(tramo='F0747-00-000',ancho_m=2.455,alcance='Balconera baja sobre ménsulas claras, inicio de vuelo superior y encuentro con bajante.'),
               dict(tramo='F0748-00-008',ancho_m=6.414,alcance='Una ventana baja, una balconera alta, continuación del vuelo y del alero. La última mitad tiene respaldo parcial.')],
       limites='Estudio de paños exteriores. El extremo del 7 y parte del testero están ocultos en las fotografías disponibles. La fábrica continua señala el fondo provisional. No certifica ausencia de huecos. Ver Trigo7/LEEME.md.',
       colision='Conservar las huellas previas. Ningún obstáculo nuevo ni sustitución. Sin portal del 7 ni pretil.',
       respaldo=dict(control='Trigo7/Contacto.json, Esquinas.json, Medidas.json y Presencia_local.json',sha256_propuesta=control,
                     sha256_binario_glb=sha(bn),igualdad='Todos los datos binarios de la propuesta aprobada son idénticos. En JSON del GLB solo cambia el nombre de la pieza.'))
    archivo=aqui.parent/'EsquinaCarcel'/'Anterior'
    archivo.mkdir(exist_ok=True)
    for ext in ['blend','glb']:(archivo/('Encuentro.'+ext)).write_bytes((temp/(nombre+'.'+ext)).read_bytes())
    (archivo/'Encuentro.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(nombre,sha(glb),meta['malla'])
