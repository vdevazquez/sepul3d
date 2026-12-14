"""Segunda partida. Dejar continuar a la mula, escuchar las dos cuentas y hacer un solo viaje."""
import sys
sys.dont_write_bytecode=True
from jugada import Path,os,Juego,abrir,sync_playwright,sha,guardar
from lecturas import resumen as lecturas
D=Path(__file__).resolve().parent
def viaje(q):
    q.caso='Una sola carga'
    q.informe['caso']=q.caso
    q.espera(480);q.copia('En vuelo, sin sujetar a la mula')
    entrada=q.espera(39*60)
    assert entrada['hilo']==34 and entrada['animal']==[31,-36.8],entrada
    q.foto('09_Grano')
    a=q.elegir_accion
    a('grano','rastro')
    q.marcha(21);q.ir([27,-38.5]);a('ines','leerOcho')
    q.diario()
    # Buscar primero la declaración de Sancha.
    q.ir(21);q.marcha(0);q.marcha(q.js('game.access.length-1.6'),'access')
    a('sancha','ayuda')
    for i,m in enumerate([6.4,12.3,20],1):
        q.marcha(m,'hill');a('oveja'+str(i),'reunir')
    q.marcha(1.3,'hill');a('sancha','testigo')
    q.marcha(0,'access');q.marcha(48);a('huellas','seguir')
    q.marcha(53.8);q.ir([54.5,-18.5])
    a('martin','confesion',via='flechas');a('martin','permiso')
    q.copia('Confesión anterior a la marca del corral')
    assert not q.s()['hechos']['MarcaCorral']
    q.ir(53.8);q.marcha(158);a('corral','marca')
    q.marcha(183);q.ir([-11.75,86.42])
    a('domingo','leerSeis');a('domingo','comparar')
    a('domingo','molino');a('escena','aro');a('escena','volver')
    a('domingo','admitir')
    assert q.s()['leidasPor']=={'Ocho':'ines','Seis':'domingo'}
    q.marcha(160);q.espera(2400,'lope');a('lope','acusar')
    q.marcha(54);q.ir([56.5,-15.6]);a('yusuf','reparacion')
    q.ir(54);q.ir([54.5,-18.5],[58.6,-18]);a('sol','trato')
    diario=q.diario('10_Cuentas')
    assert 'Lope escucha' in diario and 'Puedo ofrecer un viaje' in diario and 'callar' in diario
    a('sol','pacto',via='clic')
    q.ir([54.5,-18.5],53.8)
    q.marcha(30);q.ir([30.6,-38])
    a('mula','cubierta');q.ramal();a('descanso','pedirAyuda')
    q.ir(29);q.marcha(158)
    a('corral','cargarS2');a('corral','cargarS1')
    q.copia('Dos sacos en la mula')
    q.foto('11_Carga')
    assert q.resumen()['carga']==2
    q.marcha(21);q.ir([27,-38.5]);a('ines','descargarS2')
    assert q.s()['resolucion']=='abierta'
    q.copia('La derecha queda en el puesto')
    a('ines','descargarS1')
    q.copia('Alba privada')
    q.abrir('ines')
    q.leer('Alba en el puesto')
    q.foto('12_El_puesto')
    q.cerrar()
    q.ir(21);q.marcha(53.8);q.ir([54.5,-18.5],[58.6,-18])
    a('sol','aceptar','Confirmar el turno del viaje pendiente')
    assert 'Debo a Sol un viaje.' in q.diario()
    q.copia('Fin')
    r=q.resumen()
    assert (r['resolucion'],r['pan'],r['cola'],r['deuda']['elvira'])==('privada',12,2,1)
    inf=q.informe
    suma=lambda k:sum(t[k] for t in inf['tramos'])
    t=inf['tramos']
    assert round(q.js('game.w.data.t')*60)==suma('pasos')
    reloj={'marcha_s':sum(i['pasos']for i in t if i['via']!='espera')/60,
           'espera_s':sum(i['pasos']for i in t if i['via']=='espera')/60,
           'lectura_simulada_s':sum(i['pasos']for i in inf['lecturas'])/60,
           'animacion_s':sum(i['pasos']for i in inf['duracion_porte'])/60}
    reloj.update(total_s=sum(reloj.values()),distancia_m=round(suma('distancia'),3),
                 con_carga_m=round(suma('carga'),3),descanso_o_elipsis_min_pueblo=sum(i['minutos']for i in inf['saltos']))
    inf.update(reloj=reloj,resultado=r)
    print('Una sola carga',reloj,flush=True)
def normal(q):
    # Navegación local interceptada por browser.abrir. Es el HTML sin parámetros de pruebas.
    p=q.p
    d=q.js('game.read("auto")')
    assert d==q.js('game.w.data')
    p.goto(p.url.split('?')[0],timeout=185000)
    p.wait_for_function("()=>document.getElementById('load').hidden",timeout=220000)
    assert q.js("typeof game==='undefined'")
    q.tecla('j')
    diario=p.locator('#sheet:not([hidden])')
    diario.wait_for(timeout=30000)
    texto=diario.inner_text()
    assert 'Debo a Sol un viaje.' in texto and 'Inés recibió ambos sacos.' in texto
    assert 'Viaje de Sol confirmado' in texto
    q.foto('13_Al_reabrir')
    auto=q.js("JSON.parse(localStorage.getItem('sepulveda.v2.auto'))")
    for k in ['sacos','hechos','trabajo','resolucion','revision','deuda','dia','confianza','leidasPor']:
        assert auto['s'][k]==d['s'][k],k
    for k in ['m','trail','hilo','p']:assert auto[k]==d[k],k
    q.informe['apertura_sin_qa']={'consulta':q.js('location.search'),'diario':texto,'datos_releidos':len(auto['trail']),
        'revision':auto['s']['revision'],'posicion':auto['p'],'mula':auto['m']}
def ejecutar(html):
    os.environ['MESA']='1';os.environ['LP_NUM_THREADS']='1'
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    with sync_playwright()as pw:
        b,p=abrir(pw,960,540,qs='?qa=1&inicio=1',game=html.resolve())
        q=Juego(p,D)
        try:
            q.inicializar(html,'aventura')
            q.informe['archivos']['juntos.py']=sha(D/'juntos.py')
            viaje(q)
            q.terminar('UnViaje.json')
            normal(q)
            q.terminar('UnViaje.json')
            print('Apertura normal',q.informe['apertura_sin_qa']['revision'],flush=True)
        finally:b.close()
    lecturas(D/'UnViaje.json',nombre='LecturasUnViaje.json')
if __name__=='__main__':ejecutar(Path(sys.argv[1]).resolve())
