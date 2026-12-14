"""Cada final arranca de la copia llegada desde los pasos de canon.mjs."""
from pathlib import Path
import json,math
from jugador import sha
D=Path(__file__).resolve().parent
def verificar(q):
    q.informe['resultados']=[]
    controles=json.loads((D/'Controles.json').read_text())
    for caso in controles['casos']:
        for p in sorted(caso['controles'],key=lambda c:abs(c['min']-20)):
            for desenlace,c in sorted(p['finales'].items()):
                q.caso=caso['inicio']+'_'+str(p['min'])+'_'+desenlace
                q.importar(D/'Estados'/p['archivo'])
                assert q.s()['hechos']['Comparacion'] and not q.s()['pacto']
                assert q.s()['resolucion']=='abierta' and q.s()['hechos']['Confesion']
                assert q.js('game.w.state.activos')==p['estado']['activos']
                if desenlace=='silencio':
                    diario=q.diario()
                    assert all(s in diario for s in ['Lope escucha','Puedo ofrecer un viaje','callar'])
                    if p['min']==25:
                        q.tecla('t')
                        q.informe.setdefault('menu_nocturno',[]).append(q.panel())
                        q.cerrar()
                a=q.elegir_accion
                primera=len(q.informe['acciones'])
                if p['min']==25 and desenlace!='silencio':
                    a('descanso','amanecer')
                if desenlace=='silencio':
                    a('descanso','callar')
                elif desenlace=='publica':
                    q.marcha(160);q.espera(2400,'lope');a('lope','queja')
                    q.marcha(21);q.ir([27,-38.5]);a('ines','aceptar','Aceptar el porte y cobrar el adelanto')
                else:
                    q.ir([54.5,-18.5],[58.6,-18]);a('sol','pacto')
                    q.ir([54.5,-18.5],53.8);q.marcha(158)
                    a('descanso','pedirAyuda')
                    a('corral','cargarS1');a('corral','cargarS2')
                    q.copia('Dos en carga')
                    q.marcha(21);q.ir([27,-38.5]);a('ines','descargarS1')
                    q.copia('Uno de dos entregado')
                    if q.caso=='ramal_20_privada':
                        q.abrir('ines');q.foto('08_Puesto_cerrado');q.cerrar()
                    a('ines','descargarS2')
                    if q.caso=='ramal_20_privada':q.foto('08_Entrega_fuera_de_turno')
                if desenlace=='privada' and p['min']==20:
                    respuesta=q.informe['saltos'][-1]['mensaje']
                    assert 'Inés recogió el trigo al alba.' in respuesta,respuesta
                    assert 'El puesto' in q.informe['puesto_cerrado'][-1]['detalle'] or 'lugar de descarga' in q.informe['puesto_cerrado'][-1]['detalle']
                elif desenlace=='privada':
                    respuesta=q.informe['saltos'][-1]['mensaje']
                    assert 'Inés recibió el segundo saco.' in respuesta,respuesta
                q.copia('Desenlace')
                r=q.resumen();fin=c['final']
                for k in ['dia','resolucion','trabajo','adelanto','sacos','deuda','cola','pan','horario','ramal']:
                    assert r[k]==fin[k],(k,r,fin)
                assert [s['id']+'.'+s['accion']for s in q.informe['acciones'][primera:]]==[s['entrada']for s in c['acciones']]
                d={'xy_elvira':math.dist(r['p'],fin['p'][:2]),'xy_mula':math.dist(r['m'],fin['m']),
                   'minuto':abs(fin['minuto']-r['minuto']),'pasos':abs(round(q.js('game.w.data.t')*60)-fin['paso'])}
                assert d['xy_elvira']<.0001 and d['xy_mula']<.0001 and d['minuto']<.0001 and not d['pasos'],d
                q.informe['resultados'].append(dict(caso=q.caso,diferencias=d,**r))
                print(q.caso,fin['dia'],fin['paso'],flush=True)
                if q.caso=='ramal_20_privada':
                    aviso=q.informe['saltos'][-1]
                    print('Aviso al entregar',aviso,flush=True)
                    (D/'Aviso.json').write_text(json.dumps({'html':q.informe['archivos'][q.informe['html']],'panel':q.informe['puesto_cerrado'][-1],'aviso':aviso},ensure_ascii=False,indent=1)+'\n')
    assert len(q.informe['resultados'])==18
    q.informe['archivos']['recargas.py']=sha(D/'recargas.py')
    q.informe['archivos']['Controles.json']=sha(D/'Controles.json')
    q.terminar('Recargas.json')
