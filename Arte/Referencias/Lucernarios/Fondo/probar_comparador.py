"""Comprobación de la lámina local en ambas anchuras sin servidor ni descarga."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from urllib.parse import unquote, urlparse
import csv, hashlib, json, re, shutil

aqui = Path(__file__).parent.resolve()
raiz = aqui.parents[3]
documento = aqui / 'Comparar.html'
pagina = documento.read_text(encoding='utf-8')
for enlace in re.findall(r'(?:href|src)="(.*?)"', pagina):
    if not enlace.startswith(('https://', 'http://', '#')):
        assert (aqui / enlace).is_file(), enlace

def local(route):
    consulta = urlparse(route.request.url)
    if consulta.path == '/favicon.ico':
        return route.fulfill(status=204)
    ruta = (raiz / unquote(consulta.path).lstrip('/')).resolve()
    if consulta.hostname != 'cuaderno.invalid' or not ruta.is_relative_to(raiz) or not ruta.is_file():
        return route.abort()
    route.fulfill(path=ruta)

def comprobar(navegador, ancho, alto):
    movil = ancho < 500
    errores, imagenes, vistas = [], set(), []
    p = navegador.new_page(viewport=dict(width=ancho, height=alto), has_touch=movil)
    p.on('pageerror', lambda e: errores.append(str(e)))
    p.on('requestfailed', lambda req: errores.append(req.url))
    p.on('response', lambda respuesta: errores.append(respuesta.url)
         if respuesta.status >= 400 else None)
    p.route('**/*', local)
    p.goto('https://cuaderno.invalid/Arte/Referencias/Lucernarios/Fondo/Comparar.html')
    botones = p.locator('nav button')
    assert botones.count() == 11
    for boton in botones.all():
        nombre = boton.inner_text()
        boton.click()
        assert boton.get_attribute('aria-pressed') == 'true'
        assert p.locator('nav button[aria-pressed=true]').count() == 1
        rutas = p.evaluate('''async () => {
            const visibles = [...document.images].filter(el=>el.offsetWidth > 0);
            await Promise.all(visibles.map(el=>el.decode()));
            if (visibles.some(el=>!el.naturalWidth || !el.alt)) throw Error('Imagen sin cargar o sin texto');
            return visibles.map(el=>el.getAttribute('src'));
        }''')
        imagenes.update(rutas)
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert len(rutas) == 2
        informe = {'nombre': nombre, 'imagenes': rutas}
        if ancho == 1440 and nombre == 'Torreón':
            p.screenshot(path=str(aqui / 'Comparador.png'), full_page=True)
        opciones = p.locator('#parte option')
        totales = opciones.count()
        assert totales > 0 or nombre=='Inicio'
        assert p.locator('#seleccion').is_visible() == (totales>0)
        informe['partes_activas']=totales
        if totales:
            p.locator('#parte').select_option(index=0)
            assert p.locator('#marca').is_visible()
            p.locator('#zona').click()
            assert p.locator('#marca').is_hidden()
            ampliacion=p.locator('#zoom')
            if ampliacion.is_visible():
                ampliacion.click()
                assert ampliacion.get_attribute('aria-pressed')=='true'
                for ident in ('actual','base'):
                    escala=p.eval_on_selector('#'+ident,'e=>new DOMMatrix(getComputedStyle(e).transform).a')
                    assert escala>1.0, (nombre,escala)
                ampliacion.click()
                assert ampliacion.get_attribute('aria-pressed')=='false'
                informe['ampliacion']=escala
        if len(rutas)==2:
            barra = p.locator('#slider')
            p.locator('#izq').click()
            assert barra.input_value() == '100'
            p.locator('#der').click()
            assert barra.input_value() == '0'
            barra.press('ArrowRight')
            assert barra.input_value() == '1'
            pantalla = p.locator('#vista')
            pantalla.scroll_into_view_if_needed()
            caja = pantalla.bounding_box()
            x, y = caja['x'] + caja['width'] * .72, caja['y'] + caja['height'] * .48
            if movil:
                p.touchscreen.tap(x, y)
            else:
                p.mouse.move(x, y)
                p.mouse.down()
                p.mouse.move(caja['x'] + caja['width'] * .36, y, steps=3)
                p.mouse.up()
            valor = int(barra.input_value())
            assert abs(valor - (72 if movil else 36)) <= 1, (nombre, valor)
            assert p.evaluate("document.getElementById('vista').style.getPropertyValue('--p')") == f'{valor}%'
            informe.update(extremos=[100, 0], flecha_derecha=1, corte_pct=valor)
        vistas.append(informe)
    p.close()
    assert not errores, errores
    assert len(imagenes)==22
    return dict(ajuste_horizontal=True, ancho=ancho, alto=alto, vistas=vistas,
                imagenes_distintas=len(imagenes), gesto='toque' if movil else 'arrastre',
                errores=errores)

with sync_playwright() as pw:
    navegador = pw.chromium.launch(executable_path=shutil.which('chromium'))
    resultados = dict(motor='Chromium ' + navegador.version,
        metodo='Playwright, rutas interceptadas desde archivos locales, sin red. La prueba a 390 px simula el toque en este navegador.',
        html_sha256=hashlib.sha256(documento.read_bytes()).hexdigest(),
        ensayos=[comprobar(navegador, w, h) for w, h in [(1440,1080), (390,844)]])
    navegador.close()
(aqui / 'Prueba_comparador.json').write_text(json.dumps(resultados, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print([(e['ancho'], len(e['vistas']), e['imagenes_distintas'], len(e['errores'])) for e in resultados['ensayos']])
