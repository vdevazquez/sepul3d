"""Resumir el gesto de marcha libre, la mirada y los cuatro traslados."""
from pathlib import Path
import argparse
import json
import math
import statistics

def marcha(d):
    assert d['Hz']==60 and d['comparadas']>=200
    assert len(d['medidas'])==6447 and len(d['cuadros'])==3224
    assert all(v<1e-5 for k,v in d['desviaciones'].items() if k not in ('brazo','zCamara'))
    def segmento(lista,primero):
        return next(v for v in lista if v['primero']==primero)
    def postura(f):
        p=dict(zip(d['campos'],d['cuadros'][f],strict=True))
        assert p['cuadro']==f
        return {k:p[k] for k in ('cuadro','m_s','ramal','palmas_mm','botas_mm','hombros_mm')}
    recta=[p[9] for p in d['cuadros'][2025:2120]]
    p=statistics.quantiles(recta,n=20)
    return dict(referencia_html=d['videoFuente'],figuras=d['figuras'],ramal=d['ramal'],actuacion=d['actuacion'],
        **({'postura':d['postura']} if 'postura' in d else {}),
        muestras_cotejadas=d['comparadas'],diferencias_maximas=d['desviaciones'],
        ticks_60_Hz=segmento(d['ventanas'],1600),dibujos_30_Hz=segmento(d['dibujos'],1600),
        cabeza_lateral_mm=dict(primero=2025,fin_exclusivo=2120,minimo=min(recta),maximo=max(recta),
                               p5=round(p[0],2),p95=round(p[-1],2),sigma=round(statistics.pstdev(recta),2)),
        perfil=[postura(f) for f in (2564,2575)])

def atencion(d):
    n=d['respuesta']
    pp=d['primero']
    assert len(d['serie'])>=d['fin']-pp and n>pp
    def mostrar(i):
        p=d['serie'][i-pp]
        assert p['n']==i
        return dict(cuadro=i,cabeza_grados=p['orientacion']['fila0'],
                    giro_grados=p['angulo'],paso_de_palma_mm=p['deltaMano'])
    return dict(registro=d['guion'],partida=d['partida'],actuacion=d['versiones'],Hz=d['fps'],
                primero=pp,respuesta=n,fin_exclusivo=d['fin'],mayor_giro_grados=d['mayorGiro'],
                mayor_paso_de_palma_mm=d['mayorDesplazamiento_mm'],
                espera={k:d['espera'][k] for k in ('ines','fila0','fila1')},
                instantes=[mostrar(i) for i in [pp,pp+9,n-1,n,n+9,d['fin']]])

def esfuerzo(d):
    assert len(d['gestos'])==4 and d['frecuencia']==30
    def gesto(g):
        s=g['serie']
        t=g['t']
        assert len(s)==g['fin']-g['desde']
        def cerca(t):
            return min(s,key=lambda q:abs(q['t']-t))
        def resumen(q):
            return dict(cuadro=q['f'],espalda_grados=q['espalda'],pelvis_mm=q['pelvis'][1],saco_mm=q['saco'][1],
                        codo_derecho_grados=q['brazos'][1]['codoGrados'])
        orden=[t['salida']]+g['pisadas']
        andar=[]
        for i,j in zip(orden,orden[1:]):
            longitud=math.dist(cerca(j)['raiz'],cerca(i)['raiz'])
            if longitud>160:andar.append(j-i)
        assert andar
        antes=[x for x in s if t['toma']<=x['t']<t['salida']]
        bajo=min(antes,key=lambda q:q['pelvis'][1])
        alto=max(antes,key=lambda q:q['saco'][1])
        inicio=cerca(t['toma'])
        inclinacion=[q['espalda'] for q in s if t['salida']+.12<=q['t']<t['llegada']-.12]
        control={}
        if 'origen' in d:
            assert g['desde']==0 and g['fin']==math.ceil(30*g['duracion'])
            alzar=next(q for q in antes if q['saco'][1]-inicio['saco'][1]>=2)
            control=dict(partida=g['partida'],duracion_s=round(g['duracion'],5),
                         alzada_2_mm=resumen(alzar),
                         pelvis_recuperada_al_alzar_mm=round(alzar['pelvis'][1]-bajo['pelvis'][1],1),
                         cuadros_entre_pelvis_minima_y_alzada=alzar['f']-bajo['f'])
        return dict(viaje=g['viaje'],accion='cargar' if g['carga'] else 'descargar',cuadro_inicial=g['desde'],
                    fin_exclusivo=g['fin'],muestras=len(s),tiempos_s=t,
                    toma=resumen(inicio),pelvis_minima=resumen(bajo),saco_mas_alto_al_tomar=resumen(alto),
                    alzada_previa_mm=round(bajo['saco'][1]-inicio['saco'][1],1),
                    contactos=len(g['pisadas']),contactos_con_avance=len(andar),
                    contactos_por_segundo_con_avance=round(len(andar)/sum(andar),3),
                    inclinacion_al_caminar_grados=[min(inclinacion),max(inclinacion)],**control)
    return dict(frecuencia=d['frecuencia'],muestras=sum(len(g['serie']) for g in d['gestos']),
                gestos=[gesto(g) for g in d['gestos']],
                **({k:d[k] for k in ('origen','fuentes')} if 'origen' in d else {}))

if __name__=='__main__':
    tipos={'marcha':marcha,'atencion':atencion,'esfuerzo':esfuerzo}
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('tipo',choices=tipos)
    p.add_argument('archivo',type=Path)
    p.add_argument('salida',type=Path)
    q=p.parse_args()
    informe=tipos[q.tipo](json.loads(q.archivo.read_text()))
    q.salida.write_text(json.dumps(informe,ensure_ascii=False,indent=1)+'\n')
