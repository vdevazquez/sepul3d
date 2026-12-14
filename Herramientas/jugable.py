"""Paquete jugable de escritorio reproducible. Se mantiene la copia del proyecto separada."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import hashlib,sys,re,os
root=Path(__file__).resolve().parents[1]
dst=Path(sys.argv[1]).resolve();dst.parent.mkdir(parents=True,exist_ok=True)
files={}
for f in ['Jugar.html','JUGAR.txt','THREE-LICENSE.txt','FZSTD-LICENSE.txt','geometria.json','capas.json']:
 files[f]=(root/'PrototipoWeb'/f).read_bytes()
for f in sorted((root/'Pruebas/Mision/Partidas').glob('*.json')):
 files['Partidas/'+f.name]=f.read_bytes()
files['Partidas/10_Alba_reparada.json']=(root/'Pruebas/Mision/Jugador/Alba_reparada.json').read_bytes()
for f in ['Calles_OSM.json','Hitos_OSM.json']:
 files['Datos_OSM/'+f]=(root/'BaseOriginal/Base_Sepulveda'/f).read_bytes()
files['Fotografias.csv']=(root/'Arte/Referencias/Fotografias.csv').read_bytes()
for f in ['BarlowCondensed-OFL.txt','Manrope-OFL.txt']:
    files['Tipografia/'+f]=(root/'PrototipoWeb/Tipografia'/f).read_bytes()
files['Datos_OSM/Cauces_OSM.json']=(root/'Arte/Calles/Cauces_OSM.json').read_bytes()
files['Datos_OSM/Atributos_OSM.json']=(root/'Arte/Calles/Atributos_OSM.json').read_bytes()
for f in [] if '--sin-capturas' in sys.argv else sorted((root/'Docs/Capturas').glob('??_Alba_*.jpg')):
 files['Capturas/'+f.name]=f.read_bytes()
# Los enlaces que corresponden al taller completo se leen como rutas de consulta.
docs=['Mision.md','Historia.md','Fuentes.md','Campaña.md']
def enlace(m):
 texto,url=m.groups()
 if url.startswith(('https://','http://','#')):return m.group(0)
 if url=='../Pruebas/Mision/Jugador/Alba_reparada.json':url='Partidas/10_Alba_reparada.json'
 if url=='../Arte/Referencias/Fotografias.csv':url='Fotografias.csv'
 if url in docs or url in files or url.replace('../Pruebas/Mision/','') in files:
  return '['+texto+']('+url.replace('../Pruebas/Mision/','')+')'
 return texto+' (proyecto, `'+url.removeprefix('../')+'`)'
for f in docs:
 informe=(root/'Docs'/f).read_text(encoding='utf-8')
 texto=re.sub(r'!?\[([^\]]+)\]\(([^)]+)\)',enlace,informe)
 files[f]=texto.encode()
files['CONTENIDO.sha256']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in files.items()).encode()
with ZipFile(dst,'w') as z:
 for k,v in files.items():
  zi=ZipInfo(k,(2026,12,14,0,0,0));zi.create_system=3;zi.external_attr=0o100644<<16
  z.writestr(zi,v,compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(dst,'r') as z:
 assert z.testzip() is None
 assert len([n for n in z.namelist() if n.startswith('Partidas/')])==10
 assert z.read('Jugar.html')==(root/'PrototipoWeb/Jugar.html').read_bytes()
print(dst,dst.stat().st_size,hashlib.sha256(dst.read_bytes()).hexdigest())

