"""Empaquetar una copia completa para el editor UE. Exclusivamente fuentes, tablas y datos de ejecución."""
from pathlib import Path
import zipfile,hashlib,sys,json,shutil
base=Path(__file__).absolute().parents[1]
def sha(a):return hashlib.sha256(a).hexdigest()
emit=base/'Unreal'
emit.mkdir(exist_ok=True)
dest=emit/'Sepulveda_UE5.zip'
paths=[base/x for x in ('Sepulveda.uproject','Herramientas/portatil.sh','BaseOriginal/Base_Sepulveda/PNOA.jpg','PrototipoWeb/package.json','Docs/Unreal.md','Docs/Fuentes.md','Docs/Mision.md','Docs/Historia.md','PrototipoWeb/THREE-LICENSE.txt','PrototipoWeb/mision.js','PrototipoWeb/mision.json','PrototipoWeb/cola.js','PrototipoWeb/voces.json','PrototipoWeb/control.json','PrototipoWeb/lugares.json','BaseOriginal/Base_Sepulveda/Calles_OSM.json','BaseOriginal/Base_Sepulveda/Hitos_OSM.json','Arte/Calles/Atributos_OSM.json')]
for folder in ('Config','Source','Content','Pruebas/UE'):
 for f in (base/folder).rglob('*'):
  if f.is_file() and not any(k in f.relative_to(base).parts for k in ('Binaries','Saved','DerivedDataCache','__pycache__','Intermediate','.git','Temporal','tmp')) and f.suffix not in ('.log','.pyc','.tmp','.bak','.url','.pdb','.obj','.exe','.env','.so','.dll','.key','.user'):
   assert not f.is_symlink() and f.name[0]!='.'
   paths.append(f)
results=(base/'Pruebas/UE/resultados.txt').read_text(encoding="utf-8")
files=sorted(paths)
assert len(files)>60 and len(files)==len(set(files))
snapshot={}
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as f:
 def archivar(name,data):
  i=zipfile.ZipInfo(name,(2026,12,14,0,0,0))
  i.create_system=3
  i.external_attr=(0o100755 if name.endswith('.sh') else 0o100644)<<16
  f.writestr(i,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=7)
 for x in files:
  name=x.relative_to(base).as_posix()
  data=x.read_bytes()
  snapshot[name]=sha(data)
  archivar('Sepulveda/'+name,data)
 archivar('Sepulveda/CONTENIDO.sha256',''.join(a+'  '+b+'\n' for b,a in snapshot.items()))
 archivar('Sepulveda/LEEME.txt','''SEPÚLVEDA · EL PESO DEL AGUA

Proyecto para el Editor de Unreal Engine 5.5. Equipo de desarrollo para PC.
Extrae todo. Sigue Docs/Unreal.md antes de abrir o compilar.
Los binarios del motor se obtienen por separado con licencia de Epic Games.
Este ZIP se entrega en código fuente, con datos de ejecución y pruebas del
núcleo portátil de C++. El editor y la compilación del motor están pendientes.
La visita 3D del navegador está en Jugar/Visitar.zip. El segundo ZIP,
Jugar/Sepulveda.zip, amplía la visita a HD y permite guardar Jugar.html.

El ensayo del núcleo aislado se ejecuta en Linux con g++ y C++20 desde la
carpeta Sepulveda con bash Herramientas/portatil.sh. Ejecuta también
bash Pruebas/UE/portatil_extendido.sh con Python 3 para comprobar los
controles del diario, la cámara y las colisiones a partir de tablas.
Pruebas/UE/verificar.sh comprueba además la producción de los recursos y
requiere el árbol de fuentes completo, incluidas las mallas Blender y glTF.

Las entregas y mallas de ensayo son provisionales. Fuentes y licencias en
Docs/Fuentes.md y Content/Datos/Creditos.txt. Los vínculos a los recursos
de producción apuntan a la raíz del proyecto completo de desarrollo.
''')
with zipfile.ZipFile(dest) as f:
 assert f.testzip() is None
 for name,expected in snapshot.items():
  assert sha(f.read('Sepulveda/'+name))==expected==sha((base/name).read_bytes())
r={'zip':dest.name,'estado':'Fuentes para Editor 5.5. Sin compilar en Unreal. C++ portátil comprobado por separado.','bytes':dest.stat().st_size,'sha256':sha(dest.read_bytes()),'ficheros_de_origen':len(snapshot),'huellas_sha256':snapshot}
(emit/'huellas.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(dest,r['bytes'],r['sha256'],len(files))
