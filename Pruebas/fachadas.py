"""Prueba del registro en el juego o como cuaderno móvil de campo.
MESA=1 JUEGO=/tmp/JuegoAJ.html python Pruebas/fachadas.py AJ
python Pruebas/fachadas.py AJ --campo
"""
from browser import *
import re,sys,hashlib
campo='--campo' in sys.argv
base=BASE.parent
doc=base/'Arte/Callejero/Fachadas.html' if campo else base/'PrototipoWeb'/os.getenv('JUEGO','Jugar.html')
dest=BASE/'Web/Fachadas'/sys.argv[1]/('Campo' if campo else 'Juego')
dest.mkdir(parents=True,exist_ok=True)
def test(pw):
    b,a=abrir(pw,1366,800,qs='',game=str(doc))if campo else abrir(pw,1366,800,game=str(doc))
    a.set_default_timeout(90000)
    out={'documento_sha256':hashlib.sha256(doc.read_bytes()).hexdigest(),'navegador':b.version,'pruebas':[],'capturas':[]}
    err=[];a.on('pageerror',lambda e:err.append(str(e)))
    def ok(t):
        out['pruebas'].append(t)
        print(t,flush=True)
    def foto(n):
        a.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))')
        assert a.evaluate("()=>[...document.querySelectorAll('#facDatos,.fEnc,#facOrto,.fArea')].every(e=>e.scrollWidth<=e.clientWidth+1)")
        a.screenshot(path=str(dest/(n+'.jpg')),quality=95)
        out['capturas'].append(n)
    def comprobar(k):assert a.get_attribute('#frentes','data-frente')==k
    def buscar(k):
        a.locator('#facBuscar').fill(k)
        a.wait_for_timeout(100)
    if not campo:
        a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=200000)
        a.evaluate('()=>{game.w.data.lab=true;game.applyLayers();game.w.updateNPCs();game.draw()}')
        inicio=a.evaluate('game.w.data')
        a.keyboard.press('m')
        a.get_by_role('button',name=re.compile('Buscar una fachada')).click()
    a.wait_for_selector('#frentes[open]')
    foto('Inicio')
    buscar('Ayuntamiento');comprobar('F0551-00-001')
    foto('Trigo');ok('Búsqueda por nombre y vía')
    a.locator('#facCapa').click()
    if campo:a.locator('#facCapa').click()
    a.locator('#facGeo summary').click()
    foto('Consistorio')
    sitio=a.locator('#facPosicion').inner_text()
    assert '41.' in sitio and '3.7' in sitio and '437' in sitio
    ok('Ortofoto y coordenadas')
    if not campo:
        for i,k in enumerate(['F05','C22']):
            a.locator('[data-vista="'+k+'"]').click()
            a.wait_for_function('k=>document.querySelector("#inspeccion").dataset.toma===k',arg=k)
            a.screenshot(path=str(dest/(k+'.jpg')),quality=94)
            if not i:a.keyboard.press('Escape')
            else:a.evaluate('game.press("esc")')
            a.wait_for_selector('#frentes[open]')
            comprobar('F0551-00-001')
            assert a.evaluate('game.w.data')==inicio
        ok('Foto del Ayuntamiento y frontal 3D con retorno a la ficha')
    a.locator('#facGeo summary').click()
    a.locator('#facCapa').click()
    buscar('0591')
    buscar('F0591-00-004');comprobar('F0591-00-004')
    a.locator('#facLugar summary').click()
    foto('Azogue')
    a.locator('#facLugar summary').click()
    a.locator('#facNotas summary').click()
    texto='Prueba de exportación. Revisar la jamba. <span>texto</span>'
    a.locator('#facApunte').fill(texto)
    buscar('F0540-00-010');comprobar('F0540-00-010')
    assert not a.locator('#facApunte').input_value()
    with a.expect_download() as e:a.locator('#facDescargar').click()
    dl=e.value;dl.save_as(dest/'Prueba.json')
    exp=json.loads((dest/'Prueba.json').read_text(encoding='utf-8'))
    assert len(exp['tramos'])==2 and exp['tramos'][1]['apunte']==texto
    ok('Exportar una ficha y el apunte de otra en JSON')
    a.locator('#facArchivo').set_input_files({'name':'archivo.json','mimeType':'application/json','buffer':b'{"version":1,"tramos":[{"id":"F99999999"}]}'})
    a.wait_for_function("()=>document.getElementById('facAviso').textContent.startsWith('Archivo')")
    buscar('F0591-00-004')
    assert a.locator('#facApunte').input_value()==texto
    a.locator('#facApunte').fill('')
    def cargar():
        a.locator('#facArchivo').set_input_files(dest/'Prueba.json')
        a.wait_for_function("()=>document.getElementById('facAviso').textContent.includes('incorporados')")
    cargar()
    comprobar('F0591-00-004')
    assert a.locator('#facApunte').input_value()==texto
    a.locator('#facApunte').fill('Mantener la nota más reciente.')
    cargar()
    assert a.locator('#facApunte').input_value()=='Mantener la nota más reciente.'
    ok('Importar, rechazar un archivo ajeno y mantener la nota local en conflicto')
    a.locator('#facNotas summary').click()
    a.select_option('#facFiltro','5');comprobar('F0591-00-004')
    a.select_option('#facFiltro','1')
    a.locator('#facSiguiente').click()
    a.locator('#facAnterior').click();comprobar('F0591-00-004')
    assert '125' in a.inner_text('#facCuenta') or re.search(r'de [1-9]\d{2} tramos',a.inner_text('#facCuenta'))
    a.select_option('#facFiltro','3')
    assert a.locator('#facCamaras').inner_text()
    a.select_option('#facFiltro','0')
    buscar('Parte_0551')
    buscar('F0551-00-001')
    c=a.locator('#facMapa')
    rect=c.bounding_box()
    x,y=rect['x']+rect['width']/2,rect['y']+rect['height']/2
    a.mouse.move(x,y);a.mouse.down();a.mouse.move(x+50,y+25,steps=6);a.mouse.up()
    a.mouse.move(x+50,y+25);a.mouse.wheel(0,-600)
    a.mouse.click(x+50,y+25)
    comprobar('F0551-00-001')
    a.locator('#facFijar').click()
    ok('Filtro, selección, zoom y arrastre')
    buscar('tramo inexistente')
    assert a.is_visible('#facSin') and not a.is_visible('#facFicha')
    buscar('F0542-00-030')
    for w,h in [(390,844),(844,390),(320,580)]:
        a.set_viewport_size(dict(width=w,height=h))
        a.wait_for_timeout(200)
        foto('Frentes_'+str(w))
    ok('Tres tamaños de móvil sin desbordamientos')
    if not campo:
        a.keyboard.press('Escape')
        assert a.evaluate('game.menu')=='map'
        a.evaluate('game.press("esc")')
        assert a.evaluate('game.menu')==''
        a.set_viewport_size(dict(width=1366,height=800))
        a.keyboard.press('m')
        a.locator('#map').click()
        a.get_by_role('button',name=re.compile('tramo más cercano')).click()
        a.wait_for_selector('#frentes[open]')
        f=a.evaluate('game.registro.ficha.id')
        a.evaluate('game.press("right")')
        assert a.evaluate('game.registro.ficha.id')!=f
        a.evaluate('game.press("left")')
        comprobar(f)
        a.evaluate('game.press("esc");game.press("esc")')
        assert not a.evaluate('game.menu') and a.evaluate('game.w.data')==inicio
        ok('Entrada desde el plano, mando simulado y partida intacta')
    assert not err,err
    b.close()
    (dest/'control.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with sync_playwright()as pw:test(pw)
