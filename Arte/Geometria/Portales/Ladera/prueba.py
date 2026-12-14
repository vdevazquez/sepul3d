"""Prueba sin red. Recorre las 101 secciones, cuatro accesos rápidos y dos estados por tamaño."""
from pathlib import Path
import shutil,json,hashlib
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
pagina=P/'Perfil.html'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
datos=dict(sha256={p.name:sha(p)for p in [pagina,P/'perfil.tmpl',P/'seccion.py',P/'Nodos_prueba.json',P/'Nodos_estrecha.json',P/'Contraste.json']},ventanas=[])
with sync_playwright() as p:
    navegador=p.chromium.launch(executable_path=shutil.which('chromium'))
    datos['chromium']=navegador.version
    for x,y in ((1350,914),(390,844)):
        hoja=navegador.new_page(viewport={'width':x,'height':y})
        errores=[]
        hoja.on('pageerror',lambda e:errores.append(str(e)))
        hoja.route('**/*',lambda r:r.abort())
        hoja.set_content(pagina.read_text(encoding='utf-8'))
        assert hoja.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert hoja.locator('#mapa circle').count()==18
        assert hoja.locator('#perfil polyline').count()==3
        img=P/f'Corte_{x}.png'
        hoja.screenshot(path=str(img),full_page=True)
        for i,j in enumerate([11,39,49,70]):
            hoja.locator('button[data-u]').nth(i).click()
            assert int(hoja.locator('#cam').input_value())==j
            assert hoja.locator('button.on').count()==1
        n=hoja.evaluate('''()=>{
          let lecturas=0
          const ctl=document.querySelector('#cam')
          for(let i=0;i<=100;i++){
            ctl.value=i;ctl.dispatchEvent(new Event('input'))
            const textos=[0,1,2].map(k=>document.getElementById('z'+k).textContent)
            const esperado=datos.m[i].map(row=>val(row[36]/1000,3)+' m')
            if(JSON.stringify(textos)==JSON.stringify(esperado)&&!document.querySelector('svg').innerHTML.includes('NaN'))lecturas++
          }return lecturas
        }''')
        assert n==101
        hoja.locator('#alt').uncheck()
        assert hoja.locator('#mapa circle').count()==0 and hoja.locator('#perfil polyline').count()==1
        hoja.locator('#alt').check()
        assert hoja.locator('#mapa circle').count()==18 and hoja.locator('#perfil polyline').count()==3
        assert not errores,errores
        datos['ventanas'].append(dict(ancho=x,alto=y,secciones=n,atajos=4,estados=2,errores=errores,captura=img.name,sha256=sha(img)))
        hoja.close()
    navegador.close()
(P/'Control_lector.json').write_text(json.dumps(datos,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
print('Comprobadas todas las secciones')
