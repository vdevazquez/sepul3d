"""Prueba las vistas de la portada con dos tamaños de pantalla y resolución estrictamente local."""
from pathlib import Path
import tempfile,hashlib,json,sys,shutil,os
from playwright.sync_api import sync_playwright
sys.dont_write_bytecode=True
from comparar import D,G,salida,leer,sha,construir,fichas

def probar(carpeta):
    f=salida/'Comparar.html'
    assert f.exists()
    copia=carpeta/'Portada.html'
    construir(copia)
    report={'sha256':{k:sha(p)for k,p in [('Comparar.html',f),('comparar.py',D/'comparar.py'),
        ('comparar.tmpl',D/'comparar.tmpl'),('prueba_lector.py',Path(__file__)),
        ('Vistas.json',salida/'Vistas.json'),('Medidas.json',salida/'Medidas.json'),
        ('Reserva.json',D/'Reserva.json'),('Zocalo.json',D/'Zocalo.json'),('Malla.json',D/'Malla.json')]},
        'autonomo':{'sha256':sha(copia),'bytes':copia.stat().st_size},
        'interfaz':[],'fallos':[],'peticiones_externas':[]}
    if len(fichas)>3:
        for nombre in ['Calle.json','Malla.json','Nube.json','Tendidos.json','Encuentros.json','Lectura.json','Origen.json','Faroles.json','calle.py']:
            report['sha256']['Tendidos/'+nombre]=sha(D/'Tendidos'/nombre)
    base='http://127.0.0.1:8128/'
    raiz=base+"Geometria/Castillo/Carpinteria/"
    permitidos={raiz+'Vistas/'+p.name:p for p in (salida/'Vistas').glob('*.png')}
    permitidos.update({base+'Geometria/Castillo/Materiales/Vistas/'+p.name:p for p in (D.parent/'Materiales/Vistas').glob('*.png')})
    permitidos.update({raiz+'Tendidos/Calle/'+p.name:p for p in (D/'Tendidos/Calle').glob('*.png')})
    fotos=G.parent/'Referencias/Fotografias'
    permitidos.update({base+'Referencias/Fotografias/'+q:fotos/q for q in ('regidor.jpg','castillo.jpg')})
    with sync_playwright()as pw:
        chrome=pw.chromium.launch(executable_path=shutil.which("chromium"),args=['--disable-gpu','--renderer-process-limit=1'])
        try:
            for w,h in [(1380,860),(390,825)]:
                p=chrome.new_page(viewport={'width':w,'height':h},locale='es-ES')
                p.set_default_timeout(30000)
                p.on('pageerror',lambda e:report['fallos'].append(str(e)))
                for modo,documento in [('local',f),('autonomo',copia)]:
                    def ruta(r):
                        if modo=='local'and r.request.url in permitidos:r.fulfill(path=permitidos[r.request.url])
                        else:report['peticiones_externas'].append(r.request.url[:100]);r.abort()
                    p.route('http*://**/*',ruta)
                    p.goto('about:blank')
                    html=documento.read_text(encoding="utf-8")
                    if modo=='local':html=html.replace('<title>',f'<base href="{raiz}"><title>',1)
                    p.set_content(html,wait_until='load',timeout=90000)
                    assert p.locator('#vistas button').count()==len(fichas)
                    lecturas=[]
                    for i,(k,tit,img,grupos,nota)in enumerate(fichas):
                        nota_real=p.evaluate('''async i=>{
                         const e=id=>document.getElementById(id)
                         const test=(ok,linea)=>{if(!ok)throw new Error(vistas[i].clave+' · '+linea)}
                         const activa=n=>n.getAttribute('aria-pressed')==='true'
                         const pulsa=id=>e(id).click()
                         e('vistas').children[i].click()
                         const v=vistas[i]
                         for(const nombre of ['modeloA','modeloB']){
                          const m=e(nombre)
                          await m.decode()
                          test(m.complete&&m.naturalWidth===v.w&&m.naturalHeight===v.h,'modelo')
                         }
                         test(document.querySelectorAll('#medidas table').length===v.grupos.length,'medidas')
                         test(activa(e(v.foto)),'foto inicial')
                         for(const k of ['regidor','castillo']){
                          pulsa(k)
                          await e('foto').decode()
                          const m=e('foto')
                          test(m.naturalHeight===referencias[k].px[1]&&m.naturalWidth>900,'original')
                          test(activa(e('detalle')),'detalle')
                          pulsa('detalle')
                          test(!activa(e('detalle'))&&m.style.width==='100%','vista general')
                          pulsa('detalle')
                          test(activa(e('detalle')),'volver a detalle')
                         }
                         pulsa(v.foto)
                         await e('foto').decode()
                         const zoom=e('zooms').children
                         test(zoom.length>=2,'zoom')
                         for(let z=1;z<zoom.length;z++){
                          zoom[z].click()
                          test(activa(zoom[z]),'ampliación')
                          test(e('modeloA').style.width===e('modeloB').style.width&&parseFloat(e('modeloA').style.width)>100,'sincronismo')
                          test(document.documentElement.scrollWidth<=innerWidth,'desbordamiento de ampliación')
                         }
                         zoom[0].click()
                         test(e('modeloA').style.width==='100%'&&e('advertencia').hidden,'tamaño inicial')
                         test(document.documentElement.scrollWidth<=innerWidth,'desbordamiento')
                         for(const [id,n] of [['anterior',100],['mitad',50],['nuevo',0]]){
                          pulsa(id)
                          test(+e('corte').value===n&&e('lienzo').style.getPropertyValue('--p')===n+'%','regulador')
                         }
                         return e('nota').innerText
                        }''',i)
                        assert nota_real==nota
                        p.locator('#corte').press('ArrowRight')
                        assert p.locator('#corte').input_value()=='1'
                        p.locator('#lienzo').scroll_into_view_if_needed()
                        dim=p.locator('#lienzo').bounding_box()
                        p.mouse.move(dim['x']+dim['width']*.48,dim['y']+dim['height']*.43)
                        p.mouse.down()
                        p.mouse.move(dim['x']+dim['width']*.74,dim['y']+dim['height']*.39)
                        p.mouse.up()
                        assert abs(float(p.locator('#corte').input_value())-74)<1.1
                        p.evaluate("e('mitad').click()")
                        if modo=='local' and i==0 and os.getenv('CAPTURAS'):
                            p.evaluate('scrollTo(0,0)')
                            p.screenshot(path=str(Path(os.environ['CAPTURAS'])/f'Puerta_{w}.png'))
                        lecturas.append(k)
                        print(modo,w,k,'correcto',flush=True)
                    report['interfaz'].append(dict(modo=modo,pantalla=[w,h],pares=lecturas))
                    assert not report['fallos'] and not report['peticiones_externas']
                    p.unroute('http*://**/*',ruta)
                    print(modo,w,len(lecturas),'pares',flush=True)
                p.close()
        finally:chrome.close()
    assert f.read_text(encoding='utf-8').count('@@')==0
    if report['sha256']['Comparar.html']!=sha(f):raise RuntimeError('El comparador cambió durante la prueba. Regenerar el control.')
    (salida/'Prueba_lector.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    with tempfile.TemporaryDirectory()as d:probar(Path(d))
