"""Contrastar dos versiones bajo las mismas entradas y conservar sus trayectorias por separado."""
from pathlib import Path
import argparse
import hashlib
import itertools
import json
import math

def leer(p):
    return json.loads(p.read_text(encoding='utf-8'))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def oscilacion(puntos):
    """Buscar cambios rápidos de sentido cuando se gira en una dirección."""
    medibles=[]
    for i in range(12,len(puntos)):
        if abs(puntos[i]['yaw']-puntos[i-12]['yaw'])<.08:continue
        t=puntos[i-12:i+1]
        if max(q['v'] for q in t)>.02 or len({q['zoom'] for q in t})!=1:continue
        giros=[b['yaw']-a['yaw'] for a,b in zip(t,t[1:])]
        if min(giros)<0<max(giros):continue
        brazo=[b['brazo']-a['brazo'] for a,b in zip(t,t[1:])]
        reveses=sum(a*b<0 and min(abs(a),abs(b))>.01 for a,b in zip(brazo,brazo[1:]))
        exceso=sum(abs(x) for x in brazo)-abs(sum(brazo))
        medibles.append((round(exceso,5),reveses,i))
    peor=max(medibles,default=None)
    return dict(ventanas=len(medibles),tres_o_mas=sum(x[1]>=3 for x in medibles),
        mayor=dict(exceso_m=peor[0],inversiones=peor[1],paso_final=peor[2]) if peor else None)

def medidas(d):
    puntos=d['serie']
    giros=[]
    cambios=[]
    for a,b in zip(puntos,puntos[1:]):
        x=b['p'][0]-a['p'][0]
        y=b['p'][1]-a['p'][1]
        da=math.atan2(x,y)-b['a']
        giro=abs(math.degrees(math.atan2(math.sin(da),math.cos(da)))) if b['v']>.02 else 0
        giros.append((b['i'],giro,b['avance']))
        # La mirada ya incorpora el arrastre del ratón. Se resta la variación
        # elegida por el jugador para aislar el ajuste adicional del encuadre.
        xy=(b['mirada']-a['mirada'])-(b['yaw']-a['yaw'])
        z=(b['inclinacion']-a['inclinacion'])-(b['pitch']-a['pitch'])
        cambios.append((b['i'],b['brazo']-a['brazo'],math.degrees(math.atan2(math.sin(xy),math.cos(xy))),math.degrees(z)))
    def mayor(columna):
        x=max(cambios,key=lambda fila:abs(fila[columna]))
        return [x[0],round(x[columna],5)]
    errores=[a for a in giros if a[1]>45]
    desvios=[]
    for incorrecto,tramo in itertools.groupby(giros,key=lambda q:q[1]>45):
        if not incorrecto:continue
        parte=list(tramo)
        desvios.append(dict(desde=parte[0][0],hasta=parte[-1][0],pico_grados=round(max(k[1] for k in parte),2),
                            metros=round(sum(k[2] for k in parte),4)))
    r=d['s']
    parcial=[p for p in puntos if 0<p['presencia']<1]
    return dict(pasos=len(giros),duracion_s=r['t'],distancia_m=r['m'],final_m=r['p'],
        oscilacion=oscilacion(puntos),
        cambio_camara_max_m=r['picos']['salto'],cambio_vertical_max_grados=r['picos']['vertical'],
        variacion_brazo_m=mayor(1),giro_adicional_grados=mayor(2),inclinacion_adicional_grados=mayor(3),
        giro_camara_max_grados=r['picos']['giro'],cambios_de_visibilidad=len(r['cortes']),
        pasos_sin_cuerpo=r['oculto'],pasos_con_trama=len(parcial),
        pasos_quieta_con_trama=sum(q['v']<.02 for q in parcial),cambio_opacidad_max=r['saltoPresencia'],
        contactos_camara=r['cerca'],primer_paso_1_65=next((q['i'] for q in puntos if q['v']>=1.649),None),
        primer_paso_4_2=next((q['i'] for q in puntos if q['v']>=4.199),None),
        avance_a_mas_de_45_grados_m=round(sum(q[2] for q in errores),4),
        avance_a_mas_de_90_grados_m=round(sum(q[2] for q in errores if q[1]>90),4),
        mayor_tramo_lateral=max(desvios,key=lambda q:q['metros'],default=None))

def comparar(a,b,tramos=None,iguales=False):
    referencias=[leer(k/'Indice.json') for k in (a,b)]
    resumen={'versiones':[dict(fuentes=r['fuentes'],registro=sha(k/'Indice.json')) for r,k in zip(referencias,[a,b])],
             'recorridos':{}}
    claves=referencias[0]['resultados'].keys()
    if tramos is None:
        assert claves==referencias[1]['resultados'].keys()
    else:
        assert tramos and len(set(tramos))==len(tramos)
        assert all(set(tramos)<=r['resultados'].keys() for r in referencias)
        claves=tramos
    for nombre in claves:
        controles=[leer(p/(nombre+'.json')) for p in (a,b)]
        for d,r in zip(controles,referencias):
            assert d['s']==r['resultados'][nombre] and d['fuentes']==r['fuentes']
        assert controles[0]['guion']==controles[1]['guion'] and controles[0]['modo']==controles[1]['modo']
        v1,v2=map(medidas,controles)
        assert v1['pasos']==v2['pasos']
        pares=list(zip(controles[0]['serie'],controles[1]['serie'],strict=True))
        assert all(x['i']==y['i'] for x,y in pares)
        if iguales:
            for x,y in pares:
                if x!=y:
                    campos=sorted(k for k in set(x)|set(y) if x.get(k)!=y.get(k))
                    raise ValueError(f"{nombre}, paso {x['i']}, campos distintos {campos}")
        i=max(range(len(pares)),key=lambda i:math.dist(pares[i][0]['p'],pares[i][1]['p']))
        finales=pares[-1]
        diferencia=dict(maxima_m=round(math.dist(pares[i][0]['p'],pares[i][1]['p']),5),paso=i,
            final_m=round(math.dist(finales[0]['p'],finales[1]['p']),5),
            mirada_final_igual=all(finales[0][k]==finales[1][k] for k in ('pitch','yaw','zoom')))
        resumen['recorridos'][nombre]=dict(base=v1,candidata=v2,separacion=diferencia)
    if iguales:resumen['series_identicas']=True
    return resumen

def extremos(informe):
    """Conservar el índice de las dos fuentes y los puntos que repetir."""
    tramos=informe['recorridos']
    salida=dict(versiones=informe['versiones'],tramos=list(tramos),pasos=sum(q['base']['pasos'] for q in tramos.values()))
    if informe.get('series_identicas'):salida['series_identicas']=True
    for version in ('base','candidata'):
        muestras={k:q[version] for k,q in tramos.items()}
        resumen={k:sum(q[k] for q in muestras.values()) for k in (
            'contactos_camara','pasos_sin_cuerpo','pasos_con_trama','cambios_de_visibilidad')}
        for campo in ('cambio_camara_max_m','cambio_vertical_max_grados','variacion_brazo_m',
                      'giro_adicional_grados','inclinacion_adicional_grados','cambio_opacidad_max'):
            peor=max(muestras,key=lambda k:abs(muestras[k][campo][1]))
            paso,valor=muestras[peor][campo]
            resumen[campo]=dict(tramo=peor,paso=paso,valor=valor)
        ventanas={k:q['oscilacion'] for k,q in muestras.items() if q['oscilacion']['ventanas']}
        if ventanas:
            peor=max(ventanas,key=lambda k:ventanas[k]['mayor']['exceso_m'])
            resumen['oscilacion']=dict(ventanas=sum(t['ventanas'] for t in ventanas.values()),
                tres_o_mas=sum(t['tres_o_mas'] for t in ventanas.values()),tramo=peor,**ventanas[peor]['mayor'])
        salida[version]=resumen
    return salida

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('base','candidata','salida'):p.add_argument(k,type=Path)
    p.add_argument('--tramos',nargs='+',help='Comprobar solo estos recorridos. Deben existir en los dos bancos.')
    p.add_argument('--extremos',action='store_true',help='Conservar el conjunto de recorridos y solo los mayores cambios.')
    p.add_argument('--exigir-iguales',action='store_true',help='Comprobar la igualdad de todos los campos de cada paso.')
    q=p.parse_args()
    informe=comparar(q.base,q.candidata,q.tramos,q.exigir_iguales)
    if q.extremos:informe=extremos(informe)
    q.salida.write_text(json.dumps(informe,ensure_ascii=False,indent=1)+'\n')
