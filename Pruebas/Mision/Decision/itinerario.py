"""Entradas para dos partidas completas desde un guardado anterior a la decisión.
No importa un segundo JSON durante el recorrido. Las copias se recuperan con H.
"""
from math import dist,pi
import encuentro

def puesta(q):
    """Preparación jugada sin alterar ningún dato. Vuelve al Trigo si se eligió el silencio."""
    a=q.leer()
    assert (a['dia'],a['estado'],a['pacto'],a['sacos'])==(1,'abierta',False,{'S1':'corral','S2':'corral'})
    if q.via=='silencio':
        # Recorrer el camino de regreso hasta unos metros antes del puesto.
        hechos=q.js('game.w.data.s.hechos')
        assert all(hechos[k] for k in ('Ocho','Seis','MarcaCorral','Testigo','Confesion','OfertaSol'))
        q.andar(25.9)
    else:
        assert q.via=='pacto' and 'sol' in a['cerca']
        assert q.js('game.w.data.s.hechos.Confesion&&!game.w.data.s.hechos.Testigo')
    # Esperar en el propio juego a que se retire el aviso de la importación.
    q.tiempo(4.5)
    q.empezar()

def girar(q,yaw=-.45,pitch=.48,zoom=5.35):
    """Usar las flechas y la rueda con el controlador del juego."""
    a=q.leer()
    giro=(yaw-a['yaw']+pi)%(2*pi)-pi
    pasos=round(abs(giro)/2*q.fps)
    altura=round(abs(a['pitch']-pitch)*q.fps)
    rueda=round((zoom-q.js('game.w.data.zoom'))/.004)
    teclas={}
    if pasos:teclas['ArrowRight' if giro>0 else 'ArrowLeft']=pasos
    if altura:teclas['ArrowDown' if a['pitch']<pitch else 'ArrowUp']=altura
    for k in teclas:q.tecla(k,'down')
    antes=0
    for v in sorted(set(teclas.values())):
        q.avanzar(v-antes)
        for k,p in teclas.items():
            if p==v:q.tecla(k,'up')
        antes=v
    anterior=0
    if rueda:
        for i in range(1,9):
            parcial=round(rueda*i/8)
            if parcial!=anterior:q.rueda(parcial-anterior)
            anterior=parcial
            q.avanzar(max(1,round(q.fps/15)))
    q.tiempo(.35)
    b=q.leer()
    assert abs(b['pitch']-pitch)<.07 and abs((yaw-b['yaw']+pi)%(2*pi)-pi)<.12

def copia(q,nombre):
    q.cerrar()
    q.tecla('h')
    q.senalar('Guardar copia manual')
    q.marca(nombre+'_guardar')
    q.tiempo(1.6)
    q.clic('Guardar copia manual')
    manual=q.js('game.read("manual")')
    assert manual==q.js('game.w.data')
    assert q.marca(nombre+'_guardada')['mensaje']=='Copia guardada.'
    q.tiempo(1.25)
    q.cerrar()
    # Ver caminar a Elvira y luego regresar al instante exacto de la copia.
    q.tecla('s','down');q.tiempo(.65);q.tecla('s','up');q.tiempo(.55)
    a=q.marca(nombre+'_alejarse')
    assert a['t']>manual['t'] and dist(a['p'],manual['p'])>.15
    if q.reiniciar:q.recargar(nombre)
    q.tecla('h')
    q.senalar('Recuperar copia manual')
    q.marca(nombre+'_recuperar')
    q.tiempo(1.8)
    q.clic('Recuperar copia manual')
    assert q.js('game.w.data')==q.js('game.read("auto")')==q.js('game.read("manual")')==manual
    q.marca(nombre+'_recuperada')
    q.tiempo(1.25)
    return manual

def silencio(q):
    cantero=getattr(q.op,'beltran',False)
    inicio=q.marca('01_Regreso')
    assert not inicio['mensaje']
    # Tras la aproximación inicial, el resto de esta partida se juega con
    # teclado y ratón. Se suelta W antes de girar hacia el puesto.
    movimientos=[('w',3.04),('ArrowRight',.445),('w',1.30)]
    if cantero:
        movimientos=[('w',95/30),('ArrowRight',.4),('w',35/30),('ArrowRight',16/30),('w',8/30)]
    for tecla,tiempo in movimientos:
        q.tecla(tecla,'down')
        q.tiempo(tiempo)
        q.tecla(tecla,'up')
        if tecla=='w':q.tiempo(.25)
    if cantero:encuentro.fila(q)
    else:girar(q)
    a=q.marca('02_Puesto')
    assert (a['pan'],a['cola'],a['abierto'])==(5,3,True)
    assert a['lugar']=='Plaza del Trigo' and 'ines' in a['cerca'] and a['metros']>6
    q.tiempo(1.65)
    if cantero:encuentro.cerca(q)
    q.abrir('ines')
    assert '5 hogazas · 3 en la fila' in q.marca('03_Ines')['panel']
    q.tiempo(8.5)
    q.cerrar()
    q.tiempo(.5)
    if cantero:encuentro.fila(q)
    q.tecla('j')
    q.tiempo(1.5)
    q.libro('falta')
    d=q.marca('04_Las_tres_vias')
    for frase in ['Lope escucha','Puedo ofrecer un viaje','También puedo callar']:assert frase in d['panel']
    q.tiempo(10)
    q.cerrar()
    q.tiempo(.45)
    q.tecla('t')
    q.marca('05_Descanso')
    q.tiempo(1.1)
    q.senalar('Callar hasta mañana')
    q.marca('06_Antes_de_elegir')
    q.tiempo(4)
    q.decidir('descanso','callar','Callar hasta mañana')
    b=q.marca('07_Amanece')
    assert (b['dia'],b['pan'],b['cola'],b['estado'],b['adelanto'])==(2,3,7,'silencio','cancelado')
    assert 'Callaste.' in b['mensaje'] and b['p']==a['p'] and b['sacos']==a['sacos']
    q.tiempo(7.3)
    if cantero:
        q.tecla('j');q.libro('falta')
        assert 'Escuchar a los vecinos del Trigo.' in q.marca('07_Escuchar')['panel']
        q.tiempo(5.5);q.cerrar();q.tiempo(.45)
        encuentro.cerca(q)
    q.abrir('ines')
    c=q.marca('08_Menos_pan')
    for frase in ('3 hogazas · 7 en la fila','Me guardo el adelanto'):assert frase in c['panel']
    q.tiempo(8.5)
    if cantero:
        vecino=q.js("game.w.enLaFila().find(v=>v.id==='fila0')")
        assert vecino['nombre']=='Beltrán' and vecino['turno']=='silencio' and not vecino['anotada']
        q.cerrar();q.tiempo(.5)
        encuentro.cantero(q)
        q.senalar('Hablar con la gente de la fila');q.tiempo(1.5);q.clic('Hablar con la gente de la fila')
        if q.js("game.menu==='pick'"):
            opcion=vecino['nombre']+' · '+vecino['rasgo']
            q.senalar(opcion);q.tiempo(2.5);q.clic(opcion)
        assert vecino['saludo'] in q.marca('08_Pregunta')['panel']
        q.senalar(vecino['pregunta']);q.tiempo(5.8)
        q.decidir('fila0','escuchar',vecino['pregunta'])
        assert vecino['respuesta'] in q.marca('08_Beltran')['panel']
        q.tiempo(7.7)
    q.cerrar()
    q.tiempo(.7)
    if cantero:encuentro.volver(q)
    copia(q,'09_Memoria')
    q.tecla('j')
    d=q.marca('10_Cuaderno')
    assert 'Callé y perdí el adelanto.' in d['panel'] and 'Todavía puedo ofrecer un viaje a Martín.' in d['panel']
    q.tiempo(4)
    if cantero:
        q.libro('dicho')
        oido=q.marca('10_Oido')['panel']
        assert oido.count('Beltrán · «'+vecino['respuesta']+'»')==1
        assert 'Escuchar a los vecinos del Trigo.' not in oido
        q.tiempo(7)
    q.libro('falta')
    q.marca('11_Aun_hay_salida')
    q.tiempo(6.8)
    q.cerrar();q.tiempo(1.7)
    z=q.marca('12_Fin')
    assert z['sacos']==a['sacos'] and z['revision']==a['revision']+1+int(cantero)
    return ('callar','escuchar') if cantero else ('callar',)

def intercambio(q,persona,accion,etiqueta,marca):
    q.abrir(persona)
    q.senalar(etiqueta)
    q.marca(marca+'_oferta')
    q.tiempo(5 if persona=='corral' else (8.5 if accion.endswith('1') else 5))
    q.decidir(persona,accion,etiqueta,porte=True,marca=marca)
    q.marca(marca+'_fin')
    q.tiempo(5.5 if q.leer()['menu'] else 7.5)
    q.cerrar()

def pacto(q):
    inicio=q.marca('01_Antes')
    assert not inicio['mensaje']
    # La conversación empieza a la misma hora que en la lectura amplia.
    encuentro.mirar(q,2.64,.24,2.4,1.1)
    q.abrir('sol');q.tiempo(1.7)
    etiqueta='Firmar · Deber un viaje'
    q.senalar(etiqueta)
    q.marca('02_Oferta')
    q.tiempo(8)
    q.decidir('sol','pacto',etiqueta)
    a=q.marca('03_Deuda')
    assert a['deuda']==dict(martin=0,elvira=1,acreedor='sol') and a['pacto'] and a['estado']=='abierta'
    q.tiempo(10.5)
    q.cerrar()
    q.tecla('j');q.libro('falta');q.marca('04_Cuaderno')
    q.tiempo(6);q.cerrar()
    encuentro.mirar(q,3.10,.22,3.65,1.3)
    q.andar([[54.5,-18.5],53.8])
    q.andar(30)
    q.andar([[30.6,-38]])
    assert 'mula' in q.leer()['cerca']
    q.tecla('r');q.comprobar('mula','tomar',a['revision'])
    q.marca('05_Ramal')
    q.tiempo(.7)
    q.andar([29])
    for i,lado in enumerate(('izquierda','derecha'),1):
        q.marca(f'Viaje_{i}_ida')
        q.andar(158)
        intercambio(q,'corral',f'cargarS{i}','Cargar el saco de la '+lado,f'Viaje_{i}_cargar')
        assert q.leer()['sacos'][f'S{i}']=='mula'
        q.andar(21)
        q.andar([[27,-38.5]])
        girar(q)
        intercambio(q,'ines',f'descargarS{i}','Entregar el saco de la '+lado,f'Viaje_{i}_entregar')
        if i==1:
            d=q.marca('06_Antes_de_guardar')
            assert d['sacos']==dict(S1='horno',S2='corral') and d['deuda']==a['deuda'] and d['estado']=='abierta'
            copia(q,'07_Primera_entrega')
            q.tecla('j');q.libro('recua')
            diario=q.marca('08_Tras_recuperar')['panel']
            assert 'Saco 1 · horno' in diario and 'Saco 2 · corral' in diario
            q.tiempo(5.5);q.cerrar()
            girar(q,pitch=.22,zoom=3.65)
            q.andar([21])
    c=q.marca('09_Alba')
    assert (c['dia'],c['sacos'],c['estado'],c['pan'],c['cola'])==(2,dict(S1='horno',S2='horno'),'privada',12,2)
    # Tras comprobar la hornada en el plano abierto, escuchar a Inés de cerca.
    encuentro.cerca(q)
    q.abrir('ines')
    assert '12 hogazas · 2 en la fila' in q.marca('10_Ines')['panel']
    q.tiempo(9);q.cerrar()
    q.tecla('j');q.libro('falta')
    plaza=q.marca('11_En_la_plaza')
    assert plaza['lugar']=='Plaza del Trigo' and 'Sol' in plaza['panel']
    q.tiempo(6);q.cerrar()
    encuentro.mirar(q,-.45,.22,3.65)
    q.andar([21]);q.andar(53.8);q.andar([[54.5,-18.5],[58.6,-18]])
    # La posición de Sol al final del itinerario quedaba bajo el diálogo
    # lateral. Girar la cámara hacia la derecha antes de consultar el diario.
    girar(q,yaw=3.13,pitch=.29,zoom=3.65)
    q.marca('12_Llegada_a_Sol')
    q.tecla('j');q.libro('falta');q.marca('12_Junto_a_Sol')
    q.tiempo(4.5);q.cerrar()
    q.abrir('sol')
    oferta='Confirmar el turno del viaje pendiente'
    q.senalar(oferta)
    q.marca('13_Turno');q.tiempo(8.5)
    q.decidir('sol','aceptar',oferta)
    q.marca('14_Confirmado')
    q.tiempo(7)
    q.cerrar();q.tecla('j')
    d=q.marca('15_El_viaje_que_queda')
    assert d['trabajo']=='Viaje de Sol confirmado · pendiente' and 'Debo a Sol un viaje.' in d['panel']
    q.tiempo(5);q.cerrar();q.tiempo(1.6)
    z=q.marca('16_Fin')
    assert z['deuda']==a['deuda'] and z['revision']==inicio['revision']+7
    return ('pacto','tomar','cargarS1','descargarS1','cargarS2','descargarS2','aceptar')
