"""Repetir medias vueltas a pie y en carrera, incluidos los roces con la pared."""
from pathlib import Path
import argparse
import itertools
import json
import math
from comparar_entrada import leer,sha

def maniobra(registro):
    s=registro['serie']
    g=registro['guion']
    assert len(s)==sum(k[0] for k in g)+1 and all(q['i']==i for i,q in enumerate(s))
    assert all(q['zoom']==s[0]['zoom'] for q in s)
    if g[-1]==[60]:
        # La marcha opuesta puede empezar con un píxel de corrección.
        n=len(s)-1-60
        primero=n-g[-2][0]
        if g[-2][0]==95:primero-=1
        tecla=g[-2][1]
    else:
        assert g[-1]==[150,'w+'] and len(s)==500
        n=len(s)-1
        primero=348
        tecla='w'
    yaw=s[primero+1]['yaw']
    assert all(q['yaw']==yaw for q in s[primero+1:n+1])
    eje=yaw+math.atan2(('d' in tecla)-('a' in tecla),('w' in tecla)-('s' in tecla))
    x,y=s[primero]['p']
    tramo=s[primero:n+1]
    largo=[(q['p'][0]-x)*math.sin(eje)+(q['p'][1]-y)*math.cos(eje) for q in tramo]
    lateral=[(q['p'][0]-x)*math.cos(eje)-(q['p'][1]-y)*math.sin(eje) for q in tramo]
    # El registro se redondea a 10 micras por coordenada. Exigir 0,05 mm
    # evita contar como retroceso un cambio de la última cifra de posición.
    pasos=[b-a for a,b in zip(largo,largo[1:])]
    rachas=[len(list(u)) for atras,u in itertools.groupby(pasos,key=lambda d:d<-.00005) if atras]
    rumbo=math.degrees(math.remainder(s[n]['a']-eje,2*math.pi))
    return dict(inicio=primero,fin=n,rumbo_final_relativo_grados=round(rumbo,2),
        giro_casi_quieto=sum(q['v']<.02 and abs(q['girando'])>.3 for q in tramo[1:]),
        avance_m=round(largo[-1],5),lateral_m=round(lateral[-1],5),
        avance_minimo_m=round(min(largo),5),racha_opuesta=max(rachas,default=0),
        lateral_maximo_m=round(max(lateral,key=abs),5),
        primer_paso_mayor_de_50_mm_s=next((i for i,d in enumerate(pasos,1) if d*60>.05),None))

def resumir(carpeta):
    indice=leer(carpeta/'Indice.json')
    perfiles=indice['resultados']
    assert len(perfiles)==75
    assert all(k in indice['fuentes'] for k in ('roces','vueltas'))
    resultado={}
    series={}
    for codigo,r in perfiles.items():
        q=leer(carpeta/(codigo+'.json'))
        assert q['s']==r and q['fuentes']==indice['fuentes'] and q['modo']=='normal'
        resultado[codigo]=maniobra(q)
        if 'quieto' in codigo or 'frente' in codigo or 'tocar' in codigo:
            series[codigo]=q['serie']
    v={k:r for k,r in resultado.items() if not k.startswith('roce')}
    muro={k:r for k,r in resultado.items() if k.startswith('roce')}
    assert len(v)==58 and len(muro)==17
    sensibilidad={}
    for modo in ('M','C'):
        for inicio in ('quieto','frente','tocar'):
            k=modo+inicio
            a,b=(series[k+i] for i in ('4','6'))
            assert len(a)==len(b)
            final=resultado[k+'4']['fin']
            sensibilidad[k]=dict(diferencia_al_soltar_m=round(math.dist(a[final]['p'],b[final]['p']),5),
                                diferencia_tras_1_s_m=round(math.dist(a[-1]['p'],b[-1]['p']),5))
    p=max(muro,key=lambda k:muro[k]['racha_opuesta'])
    peor=max(v,key=lambda k:abs(v[k]['lateral_maximo_m']))
    return dict(fuentes=indice['fuentes'],registro=sha(carpeta/'Indice.json'),
        maniobras=len(v),roces=len(muro),pasos=sum(q['medidas']-1 for q in perfiles.values()),
        contactos_camara=sum(q['cerca'] for q in perfiles.values()),
        diferencia_entre_menos_y_mas_un_pixel=sensibilidad,
        peor_lateral=dict(tramo=peor,**v[peor]),
        opuestos_al_menos_un_segundo={k:r['racha_opuesta'] for k,r in muro.items() if r['racha_opuesta']>=60},
        mayor_racha_opuesta=dict(tramo=p,**muro[p]),
        ejemplos={k:resultado[k] for k in ('Mquieto5','Cquieto5','Mtocar5','Mfrente5','Cfrente5','roceD0')})

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('carpeta',type=Path)
    p.add_argument('salida',type=Path)
    q=p.parse_args()
    d=resumir(q.carpeta)
    q.salida.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
