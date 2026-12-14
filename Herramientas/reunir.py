"""Reunir los ZIP divididos únicamente si todas las partes coinciden con el manifiesto."""
from pathlib import Path
import tempfile,hashlib,zipfile,sys,json,shutil

def digest(file):
 h=hashlib.sha256()
 with file.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def reunir(manifest,output=None):
 manifest=Path(manifest).resolve()
 m=json.loads(manifest.read_text(encoding="utf-8"))
 filename=manifest.name.removesuffix('.json')
 if m['archivo']!=filename or not filename.endswith('.zip'):raise ValueError('Nombre incompatible')
 dest=Path(output or manifest.parent)/filename
 if dest.exists():
  if digest(dest)!=m['sha256']:raise FileExistsError('Copia previa diferente, se conserva. '+str(dest))
  return dest
 dest.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
  package=Path(temp)/filename
  with package.open('xb') as f:
   for i,(name,sha) in enumerate(sorted(m['partes'].items()),1):
    if name!=filename+'.%03d'%i:raise ValueError('Serie incompatible')
    part=manifest.with_name(name)
    if digest(part)!=sha:raise ValueError('Parte dañada '+name)
    with part.open('rb') as source:shutil.copyfileobj(source,f)
  if package.stat().st_size!=m['bytes'] or digest(package)!=m['sha256']:raise ValueError('Contenido no verificado')
  with zipfile.ZipFile(package) as f:
   if f.testzip():raise ValueError('Error de descompresión')
  with dest.open('xb') as out,package.open('rb') as source:shutil.copyfileobj(source,out)
 return dest
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1]
 choices=[Path(p) for p in sys.argv[1:]] or [root/'Unreal'/'Sepulveda_UE5.zip.json']
 for p in choices:print('Verificado',reunir(p))
