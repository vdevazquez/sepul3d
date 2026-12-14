"""Ensayo de la devolución en días separados con la mula. Sin cambiar coordenadas ni el reloj."""
from pathlib import Path
import json,sys,os,hashlib
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
P=D.parents[2]
J=P/'Mision/Jugador'
sys.path.insert(0,str(J))
from jugador import Partida,abrir,sync_playwright,sha
def prueba(html):
    os.environ['MESA']='1';os.environ['LP_NUM_THREADS']='1'
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    with sync_playwright()as pw:
        b,a=abrir(pw,960,540,game=html.resolve())
        q=Partida(a,D)
        try:
            q.informe.update(version=html.name,navegador=b.version,pantalla=[960,540],hashes={p.name:sha(p)for p in [html,J/'jugador.py',J/'recorrer.js',D/'partida.py']})
            q.js("()=>{game.audio.enabled=false;game.opt.sound=false}")
            a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=200000)
            # Se ejercita el controlador cada 1/60 s y se pide una sola imagen en los puntos de lectura.
            adaptador=(J/'recorrer.js').read_text()
            assert adaptador.count('game.tick(dt,{})')==2
            q.js(adaptador.replace('game.tick(dt,{})','game.tick(dt,{});w.camera(dt,false,false)'))
            q.informe.update(q.js("""()=>{const g=game.stage.renderer.getContext()
             return {gpu:g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),modelos:game.totalModelos,opciones:game.opt}}"""))
            q.nueva('Con los dos sacos de camino al Museo')
            q.hacer('descanso','callar')
            q.caminar(hasta=53.8)
            q.caminar(xy=[54.5,-18.5]);q.hacer('martin','reparar')
            q.caminar(retorno=53.8)
            q.caminar(hasta=1.7)
            q.hacer('mula','tomar')
            q.caminar(hasta=158)
            print('Corral',q.resumen(),flush=True)
            q.hacer('corral','cargarS2',porte='entero')
            q.hacer('corral','cargarS1',porte='entero')
            assert q.s()['sacos']=={'S1':'mula','S2':'mula'}
            # Al guardar y recuperar la copia se someten al validador el reloj, la ronda,
            # los personajes, el estado de los bultos y ambas posiciones.
            q.tecla('h');q.elegir('Guardar copia manual');q.cerrar()
            copia=q.js('game.read("manual")')
            assert copia['s']==q.s()
            q.tecla('h');q.elegir('Recuperar copia manual');q.cerrar()
            for k in ['p','m','s']:assert copia[k]==q.js('game.w.data.'+k)
            q.informe['copia_manual_entre_cargas_y_llegada']=True
            q.caminar(hasta=183)
            q.foto('01_Llegada')
            q.abrir('cuenta');q.informe['lectura']=q.panel()
            q.accion('cuenta','seis')
            q.caminar(hasta=160)
            q.foto('02_Al_volver')
            q.caminar(hasta=21);q.caminar(xy=[27,-38.5])
            llega=q.resumen()
            print('Puesto',llega,flush=True)
            assert llega['dia']==2 and llega['minuto']>660 and not llega['abierto']
            q.abrir('ines')
            q.informe['puesto_cerrado']=q.panel()
            q.foto('03_Puesto_cerrado')
            q.accion('ines','descargarS2',porte='entero')
            q.hacer('descanso','amanecer',etiqueta='Descansar hasta las nueve de la mañana')
            primero=q.resumen()
            assert (primero['pan'],primero['cola'],primero['carga'])==(3,7,1)
            assert q.s()['diaDevolucionTardia'] is None
            q.abrir('ines')
            q.informe['primer_amanecer']=q.panel()
            q.foto('04_Aun_falta_un_saco')
            q.accion('ines','descargarS1',porte='entero')
            segundo=q.resumen()
            assert segundo['dia']==3 and q.s()['diaDevolucionTardia']==3
            assert (segundo['pan'],segundo['cola'],segundo['carga'])==(3,7,0)
            q.hacer('descanso','amanecer',etiqueta='Descansar hasta las nueve de la mañana')
            alba=q.resumen()
            q.abrir('ines')
            q.informe['segundo_amanecer']=q.panel()
            q.foto('05_El_dia_cuatro')
            assert alba['dia']==4 and alba['resolucion']=='silencio' and alba['adelanto']=='cancelado' and alba['deuda']['elvira']==1
            assert (alba['pan'],alba['cola'],alba['carga'])==(8,4,0)
            assert not q.s()['auxilio']
            q.cerrar()
            q.tecla('j')
            q.informe['diario']=q.panel()
            q.foto('06_Diario')
            assert 'Debo a Sol un viaje.' in q.panel()['detalle']
            q.cerrar()
            q.informe.update(llegada=llega,primero=primero,segundo=segundo,alba=alba)
            q.informe['resumen']={k:sum(r[k]for r in q.informe['tramos'])for k in ['pasos','distancia_m','con_carga_m']}
            q.informe['resumen']['sha256']={f:sha(D/f)for f in q.informe['capturas']}
            q.informe['errores']=q.errores
            assert not q.errores
            print('Final',q.informe['resumen'],flush=True)
            (D/'Navegador.json').write_text(json.dumps(q.informe,ensure_ascii=False,indent=1)+'\n')
        finally:b.close()
if __name__=='__main__':prueba(Path(sys.argv[1]).resolve())
