"""Produce una lámina autónoma de F05 con puntos de contraste sobre las vistas locales."""
import sys
sys.dont_write_bytecode=True
from poses import *
doc=leer(aqui/'Comparacion.json')
marcas=[[t['nombre'],t['medido_px'],t['anterior_px'],t['propuesta_px'],*t['errores_px']]for t in doc['anclas']]
assert len(marcas)==23
assert digest(ref/'Fotografias/casa.jpg')==datos['referencia']['sha256']
base=(aqui/'plantilla.txt').read_text(encoding="utf-8")
assert base.count('__MARCAS__')==1
(aqui/'Contraste.html').write_text(base.replace('__MARCAS__',json.dumps(marcas,ensure_ascii=False)),encoding="utf-8")
