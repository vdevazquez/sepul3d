"""Verificar copias desde Ajustes en el HTML local. Requiere Playwright para Python y Chromium."""
import argparse,os,hashlib
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from browser import abrir
arg=argparse.ArgumentParser()
arg.add_argument('--guardar',action='store_true')
guardar=arg.parse_args().guardar
resultados=[]
decisiones={
    '01':('Hacer pública la deuda','publica'),
    '02':('Firmar · Deber un viaje','abierta'),
    '03':('Callar hasta mañana','silencio'),
    '06':('Entregar el saco de la derecha','privada'),
}
with sync_playwright() as pw:
    juego=Path(os.environ.get('JUEGO',base.parents[1]/'PrototipoWeb/Jugar.html')).resolve()
    navegador,pagina=abrir(pw,game=str(juego))
    capturas=base.parents[1]/'Docs/Capturas'
    errores=[]
    pagina.on('pageerror',lambda error: errores.append(str(error)))
    pagina.wait_for_function("() => !!window.game")
    for ruta in [*sorted((base/'Partidas').glob('*.json')),base/'Jugador'/'Alba_reparada.json']:
        muestra='10_Alba_reparada' if ruta.stem=='Alba_reparada' else ruta.stem
        original=json.loads(ruta.read_text(encoding='utf-8'))
        pagina.keyboard.press('h')
        with pagina.expect_file_chooser(timeout=20000) as elige:
            pagina.locator('#sheet button').filter(has_text='Importar JSON').click()
        elige.value.set_files(str(ruta))
        pagina.wait_for_function("() => !window.game.menu",timeout=20000)
        pagina.evaluate("game.draw()")
        copia=pagina.evaluate("game.w.data")
        if muestra.startswith('10'):
            assert original['plano']==2
            assert copia['plano']==8
            assert {**original,'plano':8}==copia,muestra
        else:assert original==copia,muestra
        control=pagina.evaluate("({vecinos:game.w.nearby(),pan:game.w.state.pan,cola:game.w.state.cola})")
        captura=muestra[:2] in ['07','08','09','10']
        if captura:
            assert 'ines' in control['vecinos']
            if guardar:
                pagina.evaluate("document.getElementById('message').hidden=true")
                pagina.screenshot(path=str(base/(muestra+'.png')))
                capturas.mkdir(exist_ok=True,parents=True)
                pagina.screenshot(path=str(capturas/(muestra+'.jpg')),quality=91)
            control['hogazas_visibles']=pagina.evaluate("game.stage.nodes.puesto.children.filter(n=>n.visible&&n.name.startsWith('Hogaza')).length")
            assert control['hogazas_visibles']==control['pan'],control
        if ruta.stem[:2] in decisiones:
            texto,esperada=decisiones[ruta.stem[:2]]
            pagina.keyboard.press('e')
            if pagina.evaluate('game.menu')=='pick':
                pagina.locator('#sheet button').filter(has_text='Inés').first.click(timeout=20000)
            pagina.locator('#sheet button').filter(has_text=texto).first.click(timeout=20000)
            if ruta.stem[:2]=='06':
                assert pagina.evaluate('!!game.stage.porte')
                assert pagina.evaluate('game.w.data.s.sacos.S2')=='mula'
                pagina.evaluate('game.run(Math.ceil(game.stage.porte.duracion*60)+2)')
            final=pagina.evaluate('game.w.data.s')
            assert final['resolucion']==esperada
            if ruta.stem[:2]=='02':
                assert final['pacto'] and final['deuda']['elvira']==1
            control['accion_probada']=texto
            control['resultado']=final['historial'][-1]['accion']
            if pagina.evaluate("!!game.menu"): pagina.keyboard.press('Escape')
        registro={'partida':muestra+'.json','plano_inicial':original['plano'],'plano_recuperado':copia['plano'],'estado':copia['s']['resolucion'],'dia':copia['s']['dia'],**control}
        print(registro,flush=True)
        resultados.append(registro)
    assert len(resultados)==10
    assert not errores,errores
    evidencia={'navegador':navegador.version,'vista':'1280 x 720','modo':'qa con reloj detenido',
               'prueba':'Ajustes, Importar JSON, cotejo completo del estado y dibujo por partida. Solo la 10 migra del plano 2 al 8 sin mover actores ni cambiar el relato.',
               'html_sha256':hashlib.sha256(juego.read_bytes()).hexdigest(),
               'errores':errores,'resultados':resultados}
    if guardar:
        (base/'importacion.json').write_text(json.dumps(evidencia,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    navegador.close()
