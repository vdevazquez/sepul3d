"""Contrato compartido con los datos del prototipo y trazabilidad del binario."""
from pathlib import Path
import json
import re
import hashlib

root=Path(__file__).resolve().parents[2]
datos=root/'Content'/'Datos'
def leer(p): return json.loads(p.read_text(encoding="utf-8"))
def claves(texto,grupo):
    return re.findall('"([A-Za-z0-9]+)"',texto.split(grupo+'[] = {')[1].split('};')[0])
for f in ['mision.json','voces.json','lugares.json','control.json','cotasVuelo.json']:
    assert leer(datos/f)==leer(root/'PrototipoWeb'/f),f
vuelo=leer(datos/'objetos_pnoa.json')
assert vuelo==leer(root/'Arte'/'Geometria'/'objetos_pnoa.json')
cotas=leer(datos/'cotasVuelo.json')
assert set(cotas)=={o['id'] for o in vuelo if not o['conflicto']}
for o in vuelo:
    if o['conflicto']: continue
    f=cotas[o['id']]
    if o['tipo']=='vehiculo': assert 1.0<=f['alto']<=3
    else: assert 0.39<=f['base']<f['alto']<=30 and (f['sectores'] is None or len(f['sectores'])==8)
print('   Cotas ·',sum(v.get('apoyo',False) for v in cotas.values()),'copas con apoyo LiDAR,',
      sum('base' in v and not v['apoyo'] for v in cotas.values()),'estimadas y',
      sum('base' not in v for v in cotas.values()),'turismos con alzado interpretativo.')
cl=(root/'Source'/'Sepulveda'/'Nucleo'/'Claves.h').read_text(encoding="utf-8")
s=claves(cl,'Sitios')
a=claves(cl,'Acciones')
m=leer(datos/'mision.json')
p=leer(datos/'lugares.json')
assert set(s[:7])==set(m['personas'])
assert set(a)==set(m['acciones'])
assert set(s[:-2])|{'elvira','puesto'}==set(p)
for k,v in m['personas'].items():
    assert all(v[f] for f in ('nombre','oficio','tarea','saludo','publica','privada','silencio','devuelta','recuperacion'))
    assert 0<=v['inicio']<v['fin']<1440
assert all(v['etiqueta'] and v['respuesta'] for v in m['acciones'].values())
for xy in p.values():
    assert len(xy)==2 and all(abs(v)<745 for v in xy)
r=leer(datos/'EjesOSM.json')
assert len(r)==17
original=leer(root/'BaseOriginal'/'Base_Sepulveda'/'Calles_OSM.json')
conde=next(e[2] for e in original if e[5]=='292662908')
assert conde[:2]==[dict(r)['292662915'][-1],[17.59,-9.37]]
assert {i for i,_ in r}>={'292739224','32451203','32451172','31729919','292662915'}
assert leer(root/'Sepulveda.uproject')['Modules'][0]['Name']=='Sepulveda'
print('14 OK ',len(a),'acciones,',len(m['personas']),'personas,',len(p),'posiciones,',len(r),'ejes. JSON de misión y lugares coincidentes entre web y UE.')
for f in sorted(datos.iterdir()):
    if f.is_file(): print(hashlib.sha256(f.read_bytes()).hexdigest(),f.name)

# El laboratorio debe conservar el mismo vano que su fuente de Blender.
import struct
archivo=(datos/'Maqueta.spl').read_bytes()
pos=12
for i in range(struct.unpack_from('<I',archivo,4)[0]):
    parte,n,c=struct.unpack_from('<iII',archivo,pos)
    pos+=12
    if parte==-2:
        ref=leer(root/'Arte'/'Geometria'/'azogue_tri.json')
        assert c==len(ref) and n==3*c
        for j,xyz in enumerate(v for tri in ref for v in tri):
            assert max(abs(a-b) for a,b in zip(xyz,struct.unpack_from('<3f',archivo,pos+j*12)))<1e-4
    pos+=12*(n+c)
assert pos==len(archivo)
print('15 OK  Sección de colisión Azogue idéntica a la fuente dentro de 0,1 mm de redondeo.')
for f in [*(root/'Pruebas'/'UE').glob('*.py'),root/'Content'/'Python'/'crear_mapas.py']:
    compile(f.read_text(encoding='utf-8'),str(f),'exec')
print('16 OK  Sintaxis Python de conversores, pruebas y generación de mapas. API de editor sin ejecutar.')

# El juego lee solo archivos preparados para UFS, sin invocar un intérprete ni importar los GLB.
fuente='\n'.join(f.read_text(encoding="utf-8") for f in (root/'Source'/'Sepulveda').glob('*.cpp'))
archivos=set(re.findall(r'(?:RutaDatos|LeerJSON)\(TEXT\("([A-Za-z0-9_]+\.(?:json|spl))"\)',fuente))
assert archivos and all((datos/f).is_file() and (datos/f).stat().st_size>0 for f in archivos)
assert archivos==set('Maqueta.spl Borde.spl Fauna.spl Hilos.spl Camaras.spl Recorte.spl Suelo2025.spl Puntos.spl Ensayos.spl Figuras.spl Movimientos.spl Sustituidas.json firmes.json objetos_pnoa.json cotasVuelo.json mobiliario_museo.json mobiliario_trigo.json mobiliario_lotes.json mision.json voces.json control.json lugares.json EjesOSM.json PasoAzogue.json'.split()),archivos
assert not any(f in fuente for f in ['PrototipoWeb','Arte/Geometria','BaseOriginal','FPlatformProcess::CreateProc',
                                     'FPlatformProcess::LaunchURL','WebBrowser'])
img=set(re.findall(r'"(Ms158_[0-9]{2}[vr]\.jpg)"',(root/'Source/Sepulveda/Nucleo/Pasajes.inl').read_text(encoding="utf-8")))
assert img=={'Ms158_07r.jpg','Ms158_11r.jpg','Ms158_20v.jpg'}
assert all((root/'Content'/'Historia'/f).is_file() for f in img)
assert '+DirectoriesToAlwaysStageAsUFS=(Path="Datos")' in (root/'Config'/'DefaultGame.ini').read_text(encoding="utf-8")
plugins=leer(root/'Sepulveda.uproject')['Plugins']
assert all(p.get('TargetAllowList')==['Editor'] for p in plugins if p['Name'] in ['PythonScriptPlugin','EditorScriptingUtilities'])
assert {p['Name'] for p in plugins if 'TargetAllowList' not in p}=={'EnhancedInput','ProceduralMeshComponent'}
print('17 OK ',len(archivos)+len(img),'archivos locales de ejecución detectados y presentes en la ruta declarada UFS. Python limitado al editor. Cocinado pendiente.')
