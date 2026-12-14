"""Reconstruye la propuesta ensayada sobre AN2, sin escribir en el juego."""
from pathlib import Path
import os,hashlib,difflib,tempfile
D=Path(__file__).resolve().parent
ref=(D/'../AN2/figuras.js.txt').read_text()
assert hashlib.sha256(ref.encode()).hexdigest()=='658253c7223c7929c9103e829de9e1c165eeb5d336fa6a64bb1d88c67e4c9657'
inicio=ref.index('// Al arrancar, la amplitud de la zancada')
fin=ref.index('export function mula()')
texto=ref[:inicio]+(D/'girar.inc').read_text()+ref[fin:]
salida=Path(os.environ.get('DESTINO',Path(tempfile.gettempdir())/'figurasCandidato.js'))
salida.write_text(texto)
if os.environ.get('PARCHE'):
 out=''.join(difflib.unified_diff(ref.splitlines(keepends=True),texto.splitlines(keepends=True),fromfile='a/PrototipoWeb/figuras.js',tofile='b/PrototipoWeb/figuras.js'))
 (D/os.environ['PARCHE']).write_text(out)
print(hashlib.sha256(texto.encode()).hexdigest(),salida)
