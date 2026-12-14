"""Prueba interactiva sin red. Requiere Chromium y Playwright."""
from pathlib import Path
import shutil,json,hashlib
from playwright.sync_api import sync_playwright
root=Path(__file__).parent.resolve()
html=root/'Restitucion.html'
errors=[]
with sync_playwright() as pw:
    chrome=pw.chromium.launch(executable_path=shutil.which("chromium"))
    p=chrome.new_page(viewport={'width':1420,'height':1000})
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(html.read_text(encoding='utf-8'))
    p.wait_for_function('document.images.length===2 && Array.from(document.images).every(i=>i.complete&&i.naturalWidth===960&&i.naturalHeight===1280)',timeout=12000)
    assert p.locator('#rows button').count()==10
    p.locator('#prev').check()
    assert p.locator('#markers line').count()==2
    assert '7,08 px' in p.locator('#detail').inner_text()
    p.locator('#mix').focus()
    p.keyboard.press('End')
    assert p.locator('#mix').input_value()=='100'
    p.locator('#solo2').click()
    assert p.locator('#mix').input_value()=='0'
    p.locator('#mix2').click()
    p.locator('#all').check()
    assert p.locator('#markers line').count()==6
    p.locator('#rows button').nth(5).click()
    assert '45,72 px' in p.locator('#detail').inner_text()
    p.locator('#rows button').nth(7).click()
    p.screenshot(path=str(root/'Capturas/Restitucion.png'))
    p.locator('#all').uncheck()
    p.locator('#rows button').nth(6).click()
    q=p.locator('#stage').bounding_box()
    p.mouse.move(q['x']+.5*q['width'],q['y']+.6*q['height'])
    p.mouse.down()
    p.mouse.move(q['x']+.754*q['width'],q['y']+.5*q['height'])
    p.mouse.up()
    assert abs(float(p.locator('#mix').input_value())-75)<1.1
    assert '10,33 px' in p.locator('#detail').inner_text()
    result={'ficheros':[{'nombre':t.name,'sha256':hashlib.sha256(t.read_bytes()).hexdigest()}for t in [html,root/'Capturas/Piloto_C48.png',root.parent/'Referencias/Fotografias/azogue2025.jpg']],
        'anchura_escritorio':p.evaluate('document.documentElement.scrollWidth'),'controles':p.locator('#rows button').count(),
        'drag_porcentaje':p.locator('#mix').input_value(),'chromium':chrome.version}
    p.set_viewport_size({'width':390,'height':840})
    result['anchura_movil']=p.evaluate('document.documentElement.scrollWidth')
    assert result['anchura_movil']<=390
    chrome.close()
    assert not errors,errors
    result['errores']=errors
print(result)
(root/'control_comparacion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
