"""Contraste de la persistencia y los tres amaneceres usando solo los registros entregados."""
import argparse,json,hashlib
from pathlib import Path
from math import ceil,dist
from collections import Counter

def leer(f):
    return json.loads(f.read_text(encoding='utf8'))

def comprobar_diario(eventos):
    def pendiente(e):
        assert e['menu']=='book' and 'Me falta' in e['panel']
        return e['panel'].split('Me falta\n',1)[1].split('\nLa recua')[0]
    dentro,fuera=eventos
    assert dentro['lugar']=='Plaza del Trigo' and fuera['lugar']!='Plaza del Trigo'
    t,u=map(pendiente,eventos)
    return dict(en_el_Trigo=t,fuera=u,lugar=fuera['lugar'],
        distingue=('Escuchar a los vecinos del Trigo.' in t and 'volver a la plaza' not in t.casefold()
                   and 'Volver a la Plaza del Trigo' in u and t!=u))

def comprobar_encuadres(d):
    p=d['proyecciones']
    margen={}
    for k,n in [('02_Puesto',3),('07_Amanece',7)]:
        assert not p[k]['ojo'] and p[k]['panel'] is None
        assert len(p[k]['cabezas'])==n+2
        for i in range(n):
            x,u,y,v,z=p[k]['cabezas']['fila'+str(i)]
            assert 0<x<u<d['ancho'] and 0<y<v<d['alto'] and z<1
    for k,objetivo in [('03_Ines','ines'),('08_Menos_pan','ines'),('08_Beltran','fila0')]:
        r=p[k]
        assert r['ojo']==(objetivo=='fila0')
        x,u,y,v,z=r['cabezas'][objetivo]
        assert 0<x<u<d['ancho'] and 0<y<v<d['alto'] and z<1
        distancia=r['panel'][0]-u
        assert distancia>0,(k,objetivo,distancia)
        margen[k]=dict(ancho_cabeza_px=u-x,alto_cabeza_px=v-y,margen_al_panel_px=distancia)
    primer_plano=p['08_Junto_al_cantero']
    assert primer_plano['ojo'] and primer_plano['panel'] is None
    for k in ('ines','fila0'):
        x,u,y,v,z=primer_plano['cabezas'][k]
        assert 0<x<u<d['ancho'] and 0<y<v<d['alto'] and z<1
    diferencias={}
    for a,b in [('02_Puesto','07_Amanece'),('03_Ines','08_Menos_pan')]:
        i,j=(p[k]['camara'] for k in (a,b))
        metros=dist([*i['position'],i['z']],[*j['position'],j['z']])
        giro=dist([i['yaw'],i['pitch']],[j['yaw'],j['pitch']])
        assert metros<.02 and giro<.005,(a,b,metros,giro)
        diferencias[a+' / '+b]=dict(desplazamiento_camara_m=metros,diferencia_angular_rad=giro)
    return dict(conversaciones=margen,encuadre_repetido=diferencias)

def verificar(doc,comprobar_fotos=False,encuadres=False):
    d=leer(doc)
    via=d['ruta']
    c=d['contadores']
    n=d['cuadros']
    paso=60//d['fps_salida']
    assert d['apta'] and not d['errores'] and d['Hz_simulacion']==60
    assert n*paso==c['n']==sum(c['tiempos'].values())
    assert c['s']<.05 and c['b']<.06
    assert len(d['recargas'])>=2 and d['recargas'][-1]['nombre']=='fin'
    assert all(x['antes']==x['despues'] and x['auto_identico'] for x in d['recargas'])
    if comprobar_fotos:
        for lote in [d]+([d['fuera_de_plaza']] if 'fuera_de_plaza' in d else []):
            for nombre,huella in lote['fotos'].items():
                assert hashlib.sha256((doc.parent/nombre).read_bytes()).hexdigest()==huella
    e={v['nombre']:v for v in d['eventos']}
    assert len(e)==len(d['eventos'])
    assert list(e.values())[0]['cuadro']==0 and list(e.values())[-1]['cuadro']==n
    for v in e.values():
        assert v['pasos']==paso*v['cuadro'] and v['segundo']==v['cuadro']/d['fps_salida']
    inicio=d['eventos'][0]
    fin=d['eventos'][-1]
    assert inicio['estado']=='abierta' and inicio['dia']==1 and inicio['sacos']==dict(S1='corral',S2='corral')
    assert not inicio['pacto'] and not inicio['deuda']['elvira']
    assert fin['dia']==2
    guardada,alejada,recuperada=[next(v for k,v in e.items() if k.endswith('_'+s))
                               for s in ('guardada','alejarse','recuperada')]
    assert dist(guardada['p'],alejada['p'])>.15 and alejada['t']>guardada['t']
    for k in ('dia','minuto','t','p','m','yaw','pitch','estado','deuda','trabajo','sacos','revision','ramal','adelanto','pan','cola'):
        assert guardada[k]==recuperada[k],k
    acciones=[v['evento']['accion'] for v in d['cambios']]
    for i,m in enumerate(d['cambios'],1):
        assert m['revision']==inicio['revision']+i
    assert fin['revision']==inicio['revision']+len(acciones)
    assert [v[2] for v in d['preparacion']['entradas'] if v[1]=='clic']==['Importar JSON']
    assert not any('Importar JSON' in v for v in d['entradas'])
    if 'declaraciones' in d:
        voces=d['declaraciones']
        assert acciones==['escuchar','callar']+['escuchar']*7+['noche']
        assert [(v['turno'],v['id']) for v in voces]==[('abierta','fila0')]+[('silencio','fila'+str(i)) for i in range(7)]
        assert voces[0]['respuesta']!=voces[1]['respuesta']
        assert voces[-1]['acceso']=='directo' and not e['10_Ruy']['cerca']
        assert all(x['metros']<2.65 for x in voces)
        for x in voces:
            assert e['13_Ocho_recuerdos']['panel'].count(x['nombre']+' · «'+x['respuesta']+'»')==1
        assert 'Escuchar a los vecinos del Trigo.' in e['03_Preguntar']['panel']
        assert 'Escuchar a los vecinos del Trigo.' not in e['11_Escuchados']['panel']
        assert fin['sacos']==inicio['sacos'] and not fin['abierto'] and not fin['cola']
        return dict(ruta='fila',html=d['html'],partida=d['sha_partida'],recargas=len(d['recargas']),voces=len(voces),
                    interlocutores=list(dict.fromkeys(x['nombre'] for x in voces)),orden_retirada=True)
    if via=='pacto':
        assert acciones==['pacto','tomar','cargarS1','descargarS1','cargarS2','descargarS2','aceptar']
        assert guardada['sacos']==dict(S1='horno',S2='corral') and guardada['estado']=='abierta'
        assert e['Viaje_1_entregar_fin']['cuadro']<=guardada['cuadro']<recuperada['cuadro']<e['Viaje_2_cargar_inicio']['cuadro']
        assert all(m['deuda']==dict(martin=0,elvira=1,acreedor='sol') for m in d['cambios'])
        assert fin['deuda']['elvira']==1 and fin['trabajo']=='Viaje de Sol confirmado · pendiente'
        assert len(c['cambios'])==4 and c['c']>250
        for h,v in zip(c['cambios'],d['cambios'][2:6],strict=True):
            assert ceil(h['paso']/paso)==v['cuadro'] and h['accion']==v['evento']
            assert h['sacos']==v['sacos']
        for i in (1,2):
            for gesto in ('cargar','entregar'):
                a,b,z=[e[f'Viaje_{i}_{gesto}_{fase}'] for fase in ('inicio','mitad','fin')]
                assert abs(b['fraccion']-.5)<.02
                assert b['sacos']==a['sacos'] and z['revision']==a['revision']+1
                assert z['sacos'][f'S{i}']==('mula' if gesto=='cargar' else 'horno')
        pareja=[e['11_En_la_plaza'],e['12_Junto_a_Sol']]
        puesto=e['10_Ines']
    elif via=='queja':
        assert acciones==['queja','aceptar']
        assert 'Sancha perdió un cliente.' in e['06_Un_cliente_menos']['panel']
        assert fin['trabajo']=='Porte de Inés con adelanto cobrado' and fin['adelanto']=='cobrado'
        pareja=[e['08_En_el_Trigo'],e['07_Fuera']]
        puesto=e['09_Propuesta']
    else:
        assert via=='silencio' and not d['tramos']
        if d.get('beltran'):
            assert acciones==['callar','escuchar']
            assert 'Escuchar a los vecinos del Trigo.' in e['07_Escuchar']['panel']
            assert 'Escuchar a los vecinos del Trigo.' not in e['10_Oido']['panel']
            assert e['10_Oido']['panel'].count('Beltrán · «Tres hogazas para siete.')==1
        else:assert acciones==['callar']
        assert fin['sacos']==inicio['sacos'] and fin['adelanto']=='cancelado'
        assert e['07_Amanece']['p']==e['02_Puesto']['p']
        pareja=None if d.get('beltran') else [e['11_Aun_hay_salida'],d['fuera_de_plaza']['eventos'][-1]]
        puesto=e['08_Menos_pan']
    assert puesto['lugar']=='Plaza del Trigo' and puesto['dia']==2
    assert [puesto[k] for k in ('estado','pan','cola')]=={
        'silencio':['silencio',3,7],'queja':['publica',14,1],'pacto':['privada',12,2]}[via]
    if via!='silencio':assert fin['sacos']==dict(S1='horno',S2='horno')
    if 'interrupciones' in d:
        pruebas=d['interrupciones']
        anuladas=[i for i in pruebas if i['fase']!='recargar']
        assert len(pruebas)==21 and Counter(i['accion'] for i in anuladas)==Counter({a:5 for a in acciones[2:6]})
        for prueba in pruebas:
            assert prueba['estado_antes']==prueba['estado_despues'] and prueba['manual_igual']
            assert prueba['antes']==prueba['despues'] and prueba['durante']['traslados']==1
            assert len(prueba['antes']['visible'])==len(prueba['durante']['visible'])==1
            if prueba.get('cliente'):
                a,b=(prueba['cliente'][k] for k in ('antes','despues'))
                assert (a is None and b is None) or (a and b and dist(a,b)<.001)
        if 'representaciones' in d:
            figuras=d['representaciones']
            assert len(figuras)==6
            assert figuras['Viaje_1_entregar_fin']==figuras['07_Primera_entrega_recuperada']
            assert figuras['Viaje_2_entregar_fin']==figuras['09_Alba']
            for nombre,cuenta in figuras.items():
                registro=e[nombre]
                plaza='puesto' in cuenta['sacos']
                assert cuenta['extras']==0 and plaza!=('corral' in cuenta['sacos'])
                assert cuenta['pan']==(list(range(1,registro['pan']+1)) if plaza else [])
                assert cuenta['fila']==(list(range(registro['cola'])) if plaza else [])
                for lugar,ids in cuenta['sacos'].items():
                    origen='horno' if lugar=='puesto' else lugar
                    piezas=[i for i,o in registro['sacos'].items() if o==origen]
                    if lugar=='puesto' and registro['dia']==2:piezas=[]
                    assert sorted(ids)==sorted(piezas)
    informe=dict(ruta=via,html=d['html'],partida=d['sha_partida'],duracion_s=d['duracion_s'],metros=c['m'],
        pan=puesto['pan'],fila=puesto['cola'],sacos=fin['sacos'],deuda=fin['deuda'],adelanto=fin['adelanto'],
        trabajo=fin['trabajo'],recargas=len(d['recargas']),acciones=acciones,
        diario=comprobar_diario(pareja) if pareja else dict(orden_retirada=True),
        interrupciones=len(d.get('interrupciones',[])))
    if encuadres and d.get('beltran'):informe['encuadres']=comprobar_encuadres(d)
    if 'representaciones' in d:informe['representaciones']=d['representaciones']
    if 'rostros' in d:
        informe['rostros']={}
        for nombre,r in d['rostros'].items():
            assert nombre in e and r['persona'] in ('ines','sol')
            partes=r['lectura']
            for z in partes.values():
                assert z['aislada']==z['visible']+sum(z['ocultacion'].values())
                assert z['visible']==z['despejada']+sum(z['interfaz'].values())
            informe['rostros'][nombre]=dict(persona=r['persona'],margen_panel_px=r['margen_izquierdo_del_panel_px'],
                cabeza_px=partes['cabeza']['despejada'],cara_px=partes['cara']['despejada'],
                ojos_px=partes['ojos']['despejada'],tapados_por_panel_px=partes['cabeza']['interfaz'].get('panel',0),
                recortadas=r['recortadas'])
    return informe

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('informes',nargs='+',type=Path)
    parser.add_argument('--diario',action='store_true',help='Exigir el texto específico dentro y fuera de la plaza.')
    parser.add_argument('--fotos',action='store_true',help='Comprobar también las huellas de los JPEG.')
    parser.add_argument('--encuadres',action='store_true',help='Exigir mediciones de la cámara y el panel en la toma con Beltrán.')
    parser.add_argument('--salida',type=Path)
    op=parser.parse_args()
    assert __debug__
    r=[verificar(f if f.is_file() else f/'Recorrido.json',op.fotos,op.encuadres) for f in op.informes]
    if op.encuadres:assert any('encuadres' in v for v in r)
    assert len({v['html'] for v in r})==1
    assert len({v['partida'] for v in r if v['ruta'] in ('queja','silencio','fila')})<=1
    resultado=json.dumps(r,indent=2,ensure_ascii=False)+'\n'
    print(resultado)
    if op.salida:op.salida.write_text(resultado,encoding='utf8')
    if op.diario:assert all(v['diario']['distingue'] for v in r if 'distingue' in v.get('diario',{})),'Queda una instrucción del diario sin adaptar al lugar.'
