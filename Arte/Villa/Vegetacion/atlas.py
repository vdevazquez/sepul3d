"""Escribe los mapas originales de la arboleda para la edición en Blender.
python Arte/Villa/Vegetacion/atlas.py DIRECTORIO [carpeta de salida]
Con npm ci en PrototipoWeb y Chromium de escritorio. Sin peticiones de red.
"""
from pathlib import Path
import base64,hashlib,sys,os,subprocess,json
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
raiz=Path(__file__).resolve().parents[3]
d=Path(sys.argv[1])
destino=Path(sys.argv[2])if len(sys.argv)>2 else Path(__file__).resolve().parent
destino.mkdir(parents=True,exist_ok=True)
fragmento="import {atlas} from './arboleda.js';window.resultado=atlas().image.toDataURL('image/png')"
codigo=subprocess.check_output(['node_modules/.bin/esbuild','--bundle','--log-level=error','--platform=browser','--format=iife','--loader=js'],cwd=raiz/'PrototipoWeb',input=fragmento.encode()).decode()
with sync_playwright()as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--disable-gpu','--disable-dev-shm-usage','--no-sandbox'])
    a=b.new_page()
    a.route('**/*',lambda r:r.abort())
    a.add_script_tag(content=codigo)
    png=base64.b64decode(a.evaluate('window.resultado').split(',')[1],validate=True)
    b.close()
    info={'navegador':b.version,'archivos':{}}
(destino/'Follaje.png').write_bytes(png)
assert Image.open(destino/'Follaje.png').size==(1024,1024)
# DataTexture en WebGL toma la primera fila como inferior.
c=np.fromfile(d/'Corteza.rgba',np.uint8).reshape((512,512,4))
Image.fromarray(c[::-1,:,:3]).save(destino/'Corteza.png')
for p in ['Follaje','Corteza']:
    f=destino/(p+'.png')
    im=Image.open(f)
    info['archivos'][p]=dict(sha256=hashlib.sha256(f.read_bytes()).hexdigest(),px=list(im.size),sha_pixeles=hashlib.sha256(im.tobytes()).hexdigest(),espacio='sRGB con alfa de cobertura' if p=='Follaje' else 'RGB lineal multiplicativo')
info['nota']='Mapas originales procedimentales. La rasterización de los trazos con Canvas 2D puede variar entre equipos. No se asigna ninguna especie verificada.'
(destino/'Atlas.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(info)

