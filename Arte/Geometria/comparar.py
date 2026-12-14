"""Visor de comparación óptica autónomo. Los ficheros de imagen se incorporan sin remuestrear."""
from pathlib import Path
import json,base64,hashlib
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
def uri(p,kind):return 'data:image/'+kind+';base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
photo=root.parent/'Referencias/Fotografias/azogue2025.jpg'
render=root/'Capturas/Piloto_C48.png'
source=root/'comparar.plantilla'
assert hashlib.sha256(photo.read_bytes()).hexdigest()=='0ed642a2600f9554e3493eb08d97882360e6ad3d8ca3f2d798b4bdd94a0957fc'
page=source.read_text(encoding='utf-8')
for key,v in [('OPTICA',read(root/'control_restitucion.json')),('PRUEBA',read(root/'control_umbrales.json')),('PASO',read(root/'control_paso.json'))]:
    page=page.replace('__'+key+'__',json.dumps(v,ensure_ascii=False,separators=(',',':')))
page=page.replace('__FOTO__',uri(photo,'jpeg')).replace('__C48__',uri(render,'png'))
(root/'Restitucion.html').write_text(page,encoding='utf-8')
print('Restitucion.html',len(page))
