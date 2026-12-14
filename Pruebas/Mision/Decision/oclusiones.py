"""Resumir los rayos al saco y las intersecciones de malla en las muestras de tensión."""
from collections import Counter
import argparse,json
from math import dist
from pathlib import Path
from statistics import median

def tiempos(interrupciones):
    escapes=[i for i in interrupciones if i['fase']!='recargar']
    recargas=[i for i in interrupciones if i['fase']=='recargar']
    assert len(escapes)==20 and len(recargas)==1
    for i in escapes:
        t=i['tiempos']
        assert t['tecla']=='Escape' and t['antes'] and not t['despues']
        assert 0<=t['cancelacion_ms']<=t['envio_playwright_ms']+.5
    def resumen(k):
        serie=sorted(i['tiempos'][k] for i in escapes)
        return dict(minimo=min(serie),mediana=median(serie),maximo=max(serie))
    detalles=[]
    for i in interrupciones:
        assert i['estado_antes']==i['estado_despues'] and i['manual_igual']
        pendiente=i['duracion_porte_s']-i['instante_s']
        assert pendiente>0
        if i['fase']=='ultimo':assert pendiente<=1/60+.000001
        c=i['cliente']
        detalles.append(dict(accion=i['accion'],fase=i['fase'],instante_s=i['instante_s'],
            pendiente_ms=round(pendiente*1000,3),resolucion_ms=i['tiempos'].get('cancelacion_ms'),
            retirada_cliente_m=None if c['antes'] is None or c['durante'] is None else round(dist(c['antes'],c['durante']),5),
            error_retorno_cliente_mm=None if c['antes'] is None else round(dist(c['antes'],c['despues'])*1000,5)))
    return dict(cancelaciones=len(escapes),tecla_ms=resumen('cancelacion_ms'),
        ida_y_vuelta_playwright_ms=resumen('envio_playwright_ms'),
        recarga_con_controles_ms=recargas[0]['tiempos']['recarga_con_controles_ms'],pruebas=detalles,
        criterio='Tiempo simulado hasta la confirmación y tiempo de pared en milisegundos. La tecla se mide entre la captura y la propagación de keydown en window. La ida y vuelta incluye Playwright y la liberación de la tecla. La recarga completa de la página se informa aparte. Estas duraciones excluyen el tiempo hasta que aparece la nueva imagen en pantalla.')

def intervalos(lista,prueba):
    franjas=[]
    anterior=False
    for e in lista:
        tapado=prueba(e)
        if tapado and anterior:franjas[-1][1]=e['t']
        if tapado and not anterior:franjas.append([e['t'],e['t']])
        anterior=tapado
    return franjas

def superficie(lista):
    def parte(e,k):return e['siluetas']['partes'][k]
    def medida(e,k):return parte(e,k)['visible']
    recortes=Counter(k for e in lista for k in e['siluetas']['recortadas'])
    resumen={'muestras_con_vertices_fuera_por_grupo':dict(recortes)}
    for k in lista[0]['siluetas']['partes']:
        ocultan=Counter()
        aislada=visible=0
        minimo=(float('inf'),0,0,0)
        for e in lista:
            p=parte(e,k)
            a,v=p['aislada'],p['visible']
            assert a==v+sum(p['ocultacion'].values())
            assert e['siluetas']['triangulos']>0
            ocultan.update(p['ocultacion'])
            aislada+=a
            visible+=v
            if a:minimo=min(minimo,(v/a,e['t'],v,a))
        detalle=dict(pixeles_visibles=visible,pixeles_aislados=aislada,
            porcentaje_visible=round(100*visible/aislada,2) if aislada else None,
            minimo_visible_px=min(medida(e,k) for e in lista),
            sin_superficie_visible_s=intervalos(lista,lambda e:not medida(e,k)),
            ocultan_px=dict(ocultan))
        if minimo[-1]:
            porcentaje,t,v,a=minimo
            detalle['fraccion_minima']=dict(t=t,pixeles_visibles=v,pixeles_aislados=a,porcentaje=round(100*porcentaje,2))
        resumen[k]=detalle
    cierre=lambda e:e['cerrar']>=.9999
    manos=lambda e:medida(e,'izquierda')+medida(e,'derecha')
    resumen['agarre']=dict(muestras=sum(cierre(e) for e in lista),
        sin_ninguna_mano_visible_s=intervalos(lista,lambda e:cierre(e) and not manos(e)),
        menos_de_un_cuarto_del_saco_s=intervalos(lista,lambda e:cierre(e) and medida(e,'saco')*4<parte(e,'saco')['aislada']))
    if 'rayos' in lista[0]:
        resumen['saco']['visible_sin_rayos_s']=intervalos(lista,lambda e:medida(e,'saco') and 'saco' not in e['rayos'])
    return resumen

def medir(lista):
    franjas=intervalos(lista,lambda e:'saco' not in e['rayos'] and 'sin dato' not in e['rayos'])
    rayos=Counter(v for e in lista for v in e['rayos'])
    distancias=[e['distancia_a_fila'] for e in lista if e['distancia_a_fila'] is not None]
    palmas=[d for e in lista if e['cerrar']>=.9999 for d in e['palmas']]
    assert sum(rayos.values())==5*len(lista)
    resumen=dict(muestras=len(lista),rayos=dict(rayos),muestras_sin_ningun_rayo_al_saco_s=franjas,
        distancia_minima_entre_centros_m=min(distancias,default=None),palmas_cerradas=len(palmas),
        error_maximo_de_palma_al_objetivo_m=max(palmas,default=None),
        intersecciones=[dict(t=e['t'],piezas=e['cruces']) for e in lista if e['cruces']])
    if lista and 'cara' in lista[0]:
        frente=Counter(v for e in lista for v in e['cara'])
        assert sum(frente.values())==5*len(lista)
        encuentros=sorted({tuple(p) for e in lista for p in e['entorno']})
        resumen.update(rayos_cabeza=dict(frente),
            muestras_con_cinco_rayos_tapados_a_la_cabeza_s=intervalos(lista,lambda e:'libre' not in e['cara']),
            contactos_del_entorno=[dict(piezas=p,muestras=sum(list(p) in e['entorno'] for e in lista),
                intervalos_s=intervalos(lista,lambda e:list(p) in e['entorno'])) for p in encuentros])
    if lista and 'siluetas' in lista[0]:resumen['superficie']=superficie(lista)
    if lista and 'cascos' in lista[0]:
        errores=[d for e in lista for d in e['cascos']['error_mm']]
        assert len(errores)==len(lista)*4
        resumen['cascos']=dict(marcas=len(errores),error_maximo_mm=max(errores),
            fuera_de_un_mm=sum(d>1 for d in errores),
            mula_visible_sin_sombra_s=intervalos(lista,lambda e:e['cascos']['mula'] and not e['cascos']['sombra']))
    return resumen

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('registro',type=Path)
    p.add_argument('--salida',type=Path)
    ops=p.parse_args()
    r=json.loads(ops.registro.read_text(encoding='utf8'))
    if r.get('plataforma','').startswith('Node '):
        informe={k:r[k] for k in ('plataforma','fuentes','hz_geometria','camara','maniobras')}
        informe['criterio']='Mesa de ensayo en Node con cuatro guardados. Se mide desde el inicio hasta la postura final incluida. El escenario y algunos actores secundarios están ausentes.'
        informe['portes']={k:dict(muestras=len(v),superficie=superficie(v)) for k,v in r['contactos'].items()}
    else:
        informe={'html':r['html'],'ruta':r['ruta'],'apta':r.get('apta',False),'hz_geometria':r.get('hz_geometria',5),
            'criterio':'Muestras a la frecuencia indicada y al último paso del traslado. Cinco segmentos de la cámara al cuerpo del saco. Se comprueban cruces de superficies trianguladas de Elvira o del saco con clientes visibles. El error de palma es la distancia al objetivo de animación.',
            'portes':{k:medir(v) for k,v in r['contactos'].items() if v}}
    if r.get('entorno'):
        informe['criterio']+=' Los cinco segmentos a la cabeza comprueban obstáculos ajenos a Elvira, incluido el saco. No garantizan que la cara esté orientada hacia el jugador. Los contactos con la mula, Inés y los soportes incluyen los apoyos voluntarios. Los extremos de cada intervalo indican los instantes medidos.'
    if r.get('siluetas'):
        informe['resolucion']=r['siluetas']
        informe['criterio']+=' Las superficies se calculan sobre centros de píxel con las mallas de los actores y objetos de la misión, excluidos escenario fijo, interfaz, efectos del material y antialiasing. Se divide la suma de píxeles vistos entre la suma de píxeles proyectados de la pieza aislada dentro del encuadre. La cara incluye piel, labios y ojos. La cabeza comprende además el pelo y el tocado. Los ojos pueden estar cerrados. Los intervalos indican los extremos muestreados.'
    if any('cascos' in p for p in informe['portes'].values()):
        informe['criterio']+=' Para cada casco se compara en planta el punto situado 21 mm por delante del pivote con el centro de contacto enviado al sombreador. Se incluyen las marcas atenuadas. Se comprueba aparte la visibilidad de la sombra de la mula.'
    if r.get('rostros'):
        informe['rostros']=r['rostros']
        informe['criterio']+=' En los diálogos se cruzan los píxeles visibles del interlocutor con los rectángulos de panel y avisos. Despejada indica el área después de retirar esos solapes. La caja contiene únicamente los centros de píxel de la cabeza proyectados en pantalla.'
    if r.get('interrupciones') and 'tiempos' in r['interrupciones'][0]:
        informe['interrupciones']=tiempos(r['interrupciones'])
    s=json.dumps(informe,indent=2,ensure_ascii=False)+'\n'
    print(s)
    if ops.salida:ops.salida.write_text(s,encoding='utf8')
