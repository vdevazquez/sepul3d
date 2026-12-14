from pathlib import Path
import json
base=Path(__file__).resolve().parent
leer=lambda n:json.loads((base/n).read_text('utf8'))
d=dict(vistas=leer('Presencia.json')['vistas'],centros=leer('Ajuste.json')['propuesta']['centros_s_m'])
(base/'Contraste.html').write_text((base/'plantilla.html.txt').read_text('utf8').replace('@@DATOS@@',json.dumps(d,ensure_ascii=False,separators=(',',':'))),'utf8')
