"""Propuesta de remiendo en una copia de la figura probada en AN6–7."""
from pathlib import Path
import os,hashlib,difflib,tempfile
D=Path(__file__).resolve().parent
ref=Path(os.environ.get('BASE',Path(tempfile.gettempdir())/'figurasCandidato.js')).read_text()
assert hashlib.sha256(ref.encode()).hexdigest()=='a766c1ab0bf5b2b7b451e951b86950a9821c4595b444219e2e3e8eaed05bbd06'
inicio=ref.index('export function mula()')
texto=ref[:inicio]+(D/'remiendo.inc').read_text()+ref[inicio:].replace("    acabado(p,'mula');","    acabado(p,'mula');\n    remiendo(cuerpo);",1)
salida=Path(os.environ.get('DESTINO',Path(tempfile.gettempdir())/'figurasRemiendo.js'))
salida.write_text(texto)
if os.environ.get('PARCHE'):
 out=''.join(difflib.unified_diff(ref.splitlines(keepends=True),texto.splitlines(keepends=True),fromfile='a/PrototipoWeb/figuras.js',tofile='b/PrototipoWeb/figuras.js'))
 (D/os.environ['PARCHE']).write_text(out)
print(hashlib.sha256(texto.encode()).hexdigest(),salida)
