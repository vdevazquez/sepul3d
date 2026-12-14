"""Verifica en Chromium los dos recortes con los mismos valores que Node."""
from pathlib import Path
import json,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
from browser import abrir,sync_playwright
salida=D/'Capturas'
salida.mkdir(exist_ok=True)
def leer(f):
    return json.loads((D/f).read_text(encoding='utf-8'))
ctrl,ensayo=[leer(f)['casos'] for f in ('control.json','resultado.json')]
def pico(base,caso,k):
    return base[caso+'_60']['medidas'][k]['max']
with sync_playwright() as p:
    browser,page=abrir(p,width=1464,height=924,game=str(D/'Comparar.html'),qs='')
    fallos=[]
    page.on('pageerror',lambda err:fallos.append(str(err)))
    page.wait_for_function('typeof window.prueba==="function"',timeout=10000)
    tomas={}
    ids=page.locator('#caso option').evaluate_all('(a)=>a.map(e=>e.value)')
    assert len(ids)==6
    for id in ids:
        page.select_option('#caso',id)
        lectura=page.evaluate('window.lectura()')
        assert lectura['id']==id and lectura['planos'][1]['desliz']<.01
        assert lectura['planos'][1]['error']<.01
        tomas[id]=lectura
        print(id,lectura['i'],[round(q['desliz'],3) for q in lectura['planos']],[round(q['angulo'],3) for q in lectura['planos']],flush=True)
        page.screenshot(path=str(salida/(id+'.png')))
    assert abs(tomas['retroceso']['planos'][0]['desliz']-pico(ctrl,'retroceso_andar','deslizamiento_mm'))<.01
    assert abs(tomas['freno']['planos'][0]['desliz']-pico(ctrl,'giros_bajos_andar','deslizamiento_mm'))<.01
    assert abs(tomas['carrera']['planos'][0]['angulo']-pico(ctrl,'eje_abajo_correr','giroPie_grados'))<.01
    assert tomas['carrera']['planos'][1]['angulo']<=pico(ensayo,'eje_abajo_correr','giroPie_grados')+.01
    page.select_option('#caso','cresta')
    page.click('#cuerpo')
    page.screenshot(path=str(salida/'cresta_entera.png'))
    page.mouse.move(633,441)
    page.mouse.down()
    page.mouse.move(724,474,steps=4)
    page.mouse.up()
    page.mouse.wheel(0,-95)
    page.click('#cuerpo')
    page.click('#inicio')
    page.select_option('#caso','retroceso')
    page.click('#menos')
    assert page.evaluate('window.lectura().i')==131
    page.click('#mas')
    assert page.evaluate('window.lectura()')==tomas['retroceso']
    page.click('#pausa')
    page.wait_for_function('window.lectura().i>132')
    page.click('#pausa')
    assert page.locator('#pausa').get_attribute('aria-pressed')=='false'
    page.locator('#rango').fill('132')
    assert page.evaluate('window.lectura()')==tomas['retroceso']
    page.set_viewport_size(dict(width=390,height=844))
    page.wait_for_timeout(220)
    assert page.evaluate('document.body.scrollWidth <= innerWidth')
    page.screenshot(path=str(salida/'movil.png'))
    assert not fallos,fallos
    (D/'navegador.json').write_text(json.dumps(dict(chromium=browser.version,escritorio=[1464,924],movil=[390,844],
        tomas=tomas,fallos=fallos,pruebas=['selección de seis secuencias','reproducción','pausa','avance y retroceso un cuadro','arrastre','zoom','encuadre de cuerpo entero','restaurar vista','barra de tiempo','contraste con los máximos de Node']),
        indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    browser.close()
