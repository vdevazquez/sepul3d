"""Conmutación de la variante del material a 6 m de la cámara."""
import base64,json,os,subprocess,tempfile,math
from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as carpeta,sync_playwright() as pw:
 js=Path(carpeta)/'banco.js'
 subprocess.run(['node',d/'preparar.mjs',js],check=True)
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
 w,h=1080,684
 page=browser.new_page(viewport={'width':w,'height':h})
 page.set_default_timeout(120000)
 errores=[]
 page.on('pageerror',lambda e: errores.append(str(e)))
 page.on('console',lambda a: errores.append(a.text)if a.type=='error'else None)
 page.set_content('<style>body{margin:0}</style>')
 page.add_script_tag(path=str(js));assert not errores,errores
 info=[]
 casos=[(id,r,0,yaw)for r in [2.4,4.,5.,6.,7.] for id,yaw in [('elvira',0),('elvira',math.pi),('mula',0),('oveja1',.28),('saco1',0)]]
 casos += [(id,6,10.36,yaw)for id,yaw in [('sancha',-.31),('martin',.44),('lope',.27),('mula',.2),('oveja2',-.39)]]
 for par in casos:
    datos=page.evaluate('q=>window.umbral(...q)',par)
    assert not errores,errores
    for v in ['simple','detalle']:
        img=datos.pop(v)
        if img:(d/('umbral_'+v+'.jpg')).write_bytes(base64.b64decode(img.split(',')[1]))
    info.append(datos)
    print(par,datos['cambio'],datos['n5'],datos['max'],flush=True)
 controles=[a for a in info if a['d']==6]
 registro={'chromium':browser.version,'tamano':[w,h],'errores':errores,'distancia_m':6,
    'controles':len(controles),'pixelesControl':sum(a['pixeles'] for a in controles),
    'pixelesCambiados':sum(a['cambio'] for a in controles),'superan5':sum(a['n5'] for a in controles),
    'mayorCambio':max(a['max'] for a in controles),'datos':info}
 (d/'umbral.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n')
 print({k:v for k,v in registro.items()if k!='datos'})
 assert all(a['n5']/a['pixeles']<.00005 for a in controles),registro
 assert any(a['n5']>100 for a in info if a['d']<3)
 browser.close()
