"""Recorrido de las 29 secciones y los controles en Chromium con Playwright."""
from pathlib import Path
import json,shutil
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
resultados={}
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
    resultados['motor']=browser.version
    resultados['metodo']='HTML autocontenido en memoria, navegador sin conexión'
    for width,height in [(1440,940),(390,844)]:
        page=browser.new_page(viewport=dict(width=width,height=height))
        errores=[]
        page.on('pageerror',lambda e:errores.append(str(e)))
        page.context.set_offline(True)
        page.set_content((D/'Visor.html').read_text(encoding='utf-8'))
        page.wait_for_selector('#perfil circle[data-c]')
        if width==1440:page.screenshot(path=str(D/'Visor.png'),full_page=True)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert page.locator('#count').inner_text()=='Sección 11 de 29'
        page.locator('#selector').press('Home')
        counts=[]
        for j in range(29):
            assert page.locator('#count').inner_text()==f'Sección {j+1} de 29'
            assert page.locator('#table tr').count()==4
            assert ('Referencia' in page.locator('#flag').inner_text())==(j>=22)
            points=page.locator('#perfil circle[data-c]').count()
            assert points>0
            counts.append(points)
            if j<28:page.locator('#selector').press('ArrowRight')
        assert page.locator('#next').is_disabled()
        page.locator('#prev').click()
        assert page.locator('#count').inner_text()=='Sección 28 de 29'
        page.locator('#next').click()
        page.locator('#duda').check()
        assert page.locator('#perfil rect').count()==4
        for opt in ['c1','c2','c3','c4','c5','base','integrada']:page.locator('#'+opt).uncheck()
        assert not page.locator('#perfil circle[data-c]').count()
        page.locator('#c2').check()
        assert page.locator('#perfil circle[data-c]').count()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errores
        resultados[str(width)]=dict(secciones=29,secciones_excluidas=7,minimo_visible=min(counts),
             maximo_visible=max(counts),lectura_de_teclado=True,filtros=True,sin_desbordamiento_horizontal=True,errores=errores)
        page.close()
    browser.close()
(D/'Prueba_visor.json').write_text(json.dumps(resultados,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(resultados)
