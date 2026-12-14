"""Copia local de los módulos del juego para ensayos independientes de marcha y migración."""
from pathlib import Path
import shutil,re,hashlib,sys,json,os
D=Path(__file__).resolve().parent
S=Path(os.environ.get("S",D.parent)).resolve()
raiz=S.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def congelar(destino):
 if raiz==destino or raiz in destino.parents:raise ValueError("El destino debe quedar fuera del proyecto.")
 web=raiz/'PrototipoWeb'
 capturados={}
 def copiar(p):
   p=p.resolve()
   ruta=p.relative_to(raiz)
   if str(ruta)in capturados:return
   q=destino/ruta
   if q.exists():raise FileExistsError(str(q))
   q.parent.mkdir(parents=True,exist_ok=True)
   contenido=p.read_bytes()
   q.write_bytes(contenido)
   capturados[str(ruta)]=sha(q)
   if p.suffix not in ['.js','.mjs']:return
   for ref in re.findall(r"""(?:\bfrom\s*|\bimport\s*(?:\(\s*)?)['"](\.[^'"]+)['"]""",contenido.decode()):
      v=p.parent/ref
      if v.is_file():copiar(v)
      else:raise FileNotFoundError(f"{ruta} → {ref}")
 for v in ['motor.js','geo.js','borde.js','control.json','contornos.json','figuras.js','sombraContacto.js','pisadas.js','package.json','package-lock.json']:
   copiar(web/v)
 for v in ['medicion_desembarco.json','mobiliario_pretil.json','Ladera/Techo.json']:
   copiar(S/v)
 for v in ['Ladera/package.json','Recta/package.json']:
   if (S/v).is_file():copiar(S/v)
 assert all(sha(raiz/k)==v for k,v in capturados.items())
 # Las dependencias instaladas mantienen la versión de la máquina de prueba.
 (destino/'PrototipoWeb/node_modules').symlink_to(web/'node_modules',target_is_directory=True)
 (destino/'Suma_ensayo.json').write_text(json.dumps(capturados,indent=1,ensure_ascii=False,sort_keys=True)+'\n')
 print('Módulos',len(capturados),'bytes',sum((destino/k).stat().st_size for k in capturados),'motor',capturados['PrototipoWeb/motor.js'][:10])
if __name__=='__main__':congelar(Path(sys.argv[1]).resolve())

