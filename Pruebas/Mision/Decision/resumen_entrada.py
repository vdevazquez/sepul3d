"""Contrastar los movimientos de Chromium y Node, sin mezclar el reloj de un ensayo con la tasa de presentación real."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import statistics

def leer(p):
    return json.loads(p.read_text(encoding='utf-8'))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def extraer(r):
    return [r['i'], *r['p'],r['v'],r['a'],r['yaw'],r['pitch'],r['zoom'],
            *r['cam'],r['brazo'],r['hombro'],r['mirada'],r['inclinacion'],r['presencia']]

def eventos(datos,directorio):
    observados=datos['navegacion']
    programas={k:[] for k in ('teclas','rueda','raton')}
    for codigo in datos['tramos']:
        teclas=[]
        for fila in leer(directorio/(codigo+'.json'))['guion']+[[0]]:
            n=fila[0]
            activa=fila[1] if len(fila)>1 else ''
            dx,dy,rueda=(fila[2:]+[0]*3)[:3]
            ahora=['ShiftLeft' if k=='+' else 'Key'+k.upper() for k in activa]
            programas['teclas'].extend(['keyup',k] for k in teclas if k not in ahora)
            programas['teclas'].extend(['keydown',k] for k in ahora if k not in teclas)
            teclas=ahora
            if rueda:programas['rueda'].append([rueda,0])
            if dx or dy:
                programas['raton'].append(['pointerdown',0,0])
                for i in range(1,n+1):
                    delta=[math.floor(x*i/n+.5)-math.floor(x*(i-1)/n+.5) for x in (dx,dy)]
                    programas['raton'].append(['pointermove',*delta])
                programas['raton'].append(['pointerup',0,0])
    for k,v in programas.items():
        assert all(q[-1] for q in observados[k])
        assert [q[1:-1] for q in observados[k]]==v,k
    return {k:len(v) for k,v in programas.items()}

def pantalla(datos):
    parcial=[]
    superpuesto=[]
    sombras=[]
    titulo=[]
    lentes=[]
    inicio=next(iter(datos['tramos']),None)
    for f in datos['fotos']:
        v,m=f['vista'],f['modelo']
        p=v.get('presencia',0 if v['shoulder'] else 1)
        assert 0<=p<=1
        assert f['visible']!=v['shoulder'],f['archivo']
        if m.get('sombra') and not f['visible']:
            sombras.append(f['archivo'])
        if 'lente' in datos:
            assert bool(m.get('lente'))==f['visible']
            if m['lente']:lentes.append(dict(foto=f['archivo'],**m['lente']))
        if 0<p<1:
            parcial.append(dict(foto=f['archivo'],presencia=round(p,4),materiales=m['materiales'],trama=m['trama']))
        if inicio and f['archivo'].startswith(inicio+'_') and f['t']<=.4:
            i=f['rotulos']['intro']
            titulo.append(dict(paso=round(f['t']*60),velocidad=round(f['velocidad'],4),visible=i['visible'],
                               destino=i.get('destino'),opacidad_css=i['opacidad']))
        if not (e:=f['elvira']):continue
        intro=f['rotulos']['intro']
        if not intro['visible'] or float(intro['opacidad'])<=0:continue
        # Este segmento representa la posición aproximada de la persona en
        # pantalla. No distingue las transparencias de cada letra o pliegue.
        puntos=[]
        for i,linea in enumerate(intro.get('lineas',[])):
            a,b,c,d=linea['limites']
            if max(e['pie'][0],e['cabeza'][0])<a or min(e['pie'][0],e['cabeza'][0])>c:continue
            if min(d,e['pie'][1])>max(b,e['cabeza'][1]):puntos.append(i+1)
        if puntos:superpuesto.append([f['archivo'],puntos])
    salida=dict(trama=parcial,titulo_ante_el_eje_de_elvira=superpuesto,sombra_sin_cuerpo=sombras,titulo=titulo)
    if lentes:
        salida['lente']=dict(guion=datos['lente'],fotos=len(lentes),triangulos=sum(q['caras'] for q in lentes),
            menor_margen=min(lentes,key=lambda q:q['margen_esfera_mm']),
            por_revisar=[q for q in lentes if max(q['margen_esfera_mm'],q['margen_frontal_mm'])<=0])
    return salida

def fijo(datos,directorio,pruebas,comparar):
    assert not datos['en_vivo'] and not datos['inicio_real']
    vinculados={}
    for codigo,r in datos['tramos'].items():
        p=directorio/(codigo+'.json')
        assert r['sha']==sha(p)
        src=leer(p)
        assert len(src['serie'])==r['pasos']
        proporcion=sum(x[3] for x in src['serie'])/60
        vinculo=dict(pasos=r['pasos'],avance_m=round(proporcion,4),cambios=r['cambios'],mayor_desplazamiento=r['salto'],
                     mayor_inclinacion=r['inclinacion'],final=src['serie'][-1][:15])
        archivo=next((x/(codigo+'.json') for x in pruebas if (x/(codigo+'.json')).is_file()),None)
        if archivo:
            banco=leer(archivo)
            assert src['guion']==banco['guion'] and len(banco['serie'])==len(src['serie'])+1
            campos=src['campos'][:15]+[src['campos'][-1]]
            errores=[0.0]*len(campos)
            primera=None
            for i,(a,b) in enumerate(zip(src['serie'],banco['serie'][1:],strict=True),1):
                deltas=[abs(j-k) for j,k in zip(a[:15]+[a[-1]],extraer(b),strict=True)]
                if max(deltas)>1e-4 and not primera:
                    primera=dict(paso=i,campos=[c for c,x in zip(campos,deltas) if x>1e-4])
                errores=[max(e,c) for e,c in zip(errores,deltas)]
            vinculo['banco']=dict(registro=sha(archivo),maximo_diferencia=dict(zip(campos,map(lambda x:round(x,7),errores))),
                                  primer_desacuerdo=primera)
            if comparar:
                assert not primera,(codigo,primera)
        elif comparar:
            raise FileNotFoundError(codigo)
        vinculados[codigo]=vinculo
    return vinculados

def portada(datos):
    assert datos['inicio_real'] and not datos['pagina']['qa']
    t=datos['navegacion']['titulo']
    mostrados=[q for q in t if not q[2]]
    ocultos=[q for q in t if q[2]]
    assert mostrados and ocultos
    libre=next(q[0] for q in datos['navegacion']['pantallas'] if q[1]=='JUEGO VISIBLE')
    return dict(carga_oculta_ms=round(libre,1),
                primera_muestra_titulo_ms=round(mostrados[0][0],1),
                lectura_del_dom_ms=round(datos['aparicion'],1),
                titulo_visible_ms=round(ocultos[0][0]-mostrados[0][0],1),
                primera_visibilidad=mostrados[0][3],ultima_visibilidad=mostrados[-1][3],
                antes_de_retirar=mostrados[-1][4],marcas=len(t),
                primera_copia=datos['primeraCopia'],pantallas=datos['navegacion']['pantallas'])

def vivo(datos):
    assert datos['en_vivo'] and not datos['inicio_real']
    nav=datos['navegacion']
    inicio,fin=nav['teclas'][0][0],nav['teclas'][-1][0]
    cuadros=nav['cuadros']
    assert all(t[-1] for grupo in ('teclas','rueda','raton') for t in nav[grupo])
    mientras=[q for q in cuadros if inicio<=q[0]<=fin]
    intervalos=[r[0]-q[0] for q,r in zip(mientras,mientras[1:])]
    assert intervalos
    tiempo=(mientras[-1][0]-mientras[0][0])/1000
    simulado=mientras[-1][2]-mientras[0][2]
    mov=sum(math.dist(u[3:5],v[3:5]) for u,v in zip(mientras,mientras[1:]))
    respuestas=[]
    lecturas=nav.get('lecturas')
    if lecturas is not None:
        assert lecturas and all(abs((b[1]-a[1])-1/60)<.00002 for a,b in zip(lecturas,lecturas[1:]))
    ejes={'KeyW':(0,1),'KeyD':(1,0),'KeyA':(-1,0),'KeyS':(0,-1)}
    for i in range(0,len(nav['pulsos']),2):
        a,b=nav['pulsos'][i:i+2]
        assert a[0]==b[0] and a[1]=='keydown' and b[1]=='keyup'
        respuestas.append(dict(tecla=a[0],ms_pulsado=round(nav['teclas'][i+1][0]-nav['teclas'][i][0],2),
                              pasos=round(60*(b[2]-a[2])),metros=round(math.dist(a[3:5],b[3:5]),3)))
        if lecturas is not None:
            inicio_t=nav['teclas'][i][0]
            fin_t=nav['teclas'][i+1][0]
            siguiente=nav['teclas'][i+2][0] if i+2<len(nav['teclas']) else math.inf
            movidas=[q for q in lecturas if inicio_t<=q[0]<siguiente and tuple(q[2:4])==ejes[a[0]]]
            respuestas[-1]['motor']=dict(pasos_con_entrada=len(movidas),
                pasos_tras_soltar=sum(q[0]>=fin_t for q in movidas),
                primer_paso_ms=round(movidas[0][0]-inicio_t,2) if movidas else None,
                avance_con_entrada_m=round(sum(q[4] for q in movidas),4))
    return dict(muestras=len(mientras),intervalos=len(intervalos),real_s=round(tiempo,3),juego_s=round(simulado,3),
                proporcion_reloj=round(simulado/tiempo,4),media_rAF_hz=round(len(intervalos)/tiempo,3),
                mediana_ms=round(statistics.median(intervalos),2),maximo_ms=round(max(intervalos),2),
                sobre_240_ms=sum(dt>240 for dt in intervalos),avance_acumulado_m=round(mov,3),
                mayor_velocidad_m_s=round(max(c[5] for c in mientras),3),pulsaciones=respuestas,
                raton_px=[sum(c[i] for c in nav['raton'] if c[1]=='pointermove') for i in [2,3]])

def resumen(p,pruebas=(),comparar=True):
    directorio=p if p.is_dir() else p.parent
    archivo=directorio/'Entrada.json'
    d=leer(archivo)
    assert d['terminado'] and not d['errores'] and not d['navegacion']['errores']
    for foto in d['fotos']:
        assert foto['sha']==sha(directorio/foto['archivo'])
    r=dict(html=d['html'],ancho=d['ancho'],alto=d['alto'],registro=sha(archivo),navegador=d['navegador'],
           inicio_real=d['inicio_real'],en_vivo=d['en_vivo'],camara_suave=d['camara_suave'],URL=d['qs'],fotos=len(d['fotos']))
    if 'cpu' in d:r.update(cpu=d['cpu'],hilos_mesa=d['hilos_mesa'])
    if 'motor' in d:r.update(motor=d['motor'],lienzo=d['lienzo'],antialias=d['antialias'])
    if 'detalle' in d:r.update(detalle=d['detalle'])
    if d['inicio_real']:
        r.update(portada=portada(d))
    elif d['en_vivo']:
        r.update(reloj=vivo(d))
    else:
        r.update(controles=fijo(d,directorio,pruebas,comparar),presentacion=pantalla(d),eventos=eventos(d,directorio))
    if d.get('subtitulos'):r.update(subtitulos=d['subtitulos'])
    return r

def breve(d):
    """Conservar los extremos y el identificador de los datos completos."""
    r=dict(d)
    if 'portada' in r:
        p=r['portada']=dict(r['portada'])
        pantallas=p.pop('pantallas')
        p['cambios_carga']=len(pantallas)
        p['primera_y_ultima']=[pantallas[0],pantallas[-1]] if pantallas else []
    if 'controles' not in r:return r
    c=r.pop('controles')
    r['tramos']={k:x['pasos'] for k,x in c.items()}
    r['pasos']=sum(r['tramos'].values())
    r['recorrido_m']=round(sum(x['avance_m'] for x in c.values()),3)
    r['cambios_visibilidad']=sum(len(x['cambios']) for x in c.values())
    r['sin_banco']=[k for k,x in c.items() if 'banco' not in x]
    r['desacuerdos']={k:x['banco']['primer_desacuerdo'] for k,x in c.items() if x.get('banco',{}).get('primer_desacuerdo')}
    errores={}
    for q in c.values():
        for campo,v in q.get('banco',{}).get('maximo_diferencia',{}).items():
            errores[campo]=max(errores.get(campo,0),v)
    r['mayor_diferencia']=errores
    for k,f in [('mayor_desplazamiento','desplazamiento'),('mayor_inclinacion','vertical')]:
        nombre=max(c,key=lambda n:abs(c[n][k][f]))
        r[k]=dict(tramo=nombre,paso=c[nombre][k]['paso'],valor=round(c[nombre][k][f],6))
    pantalla=r['presentacion']=dict(r['presentacion'])
    mezcla=pantalla.pop('trama')
    pantalla['fotos_con_trama']=len(mezcla)
    pantalla['trama_incompleta']=[q for q in mezcla if not q['materiales'] or q['materiales']!=q['trama']]
    return r

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('carpeta',type=Path)
    p.add_argument('--banco',nargs='*',type=Path,default=[])
    p.add_argument('--informar',action='store_true',help='Registrar diferencias sin exigir que coincidan las trayectorias.')
    p.add_argument('--breve',action='store_true',help='Guardar las medidas extremas y las diferencias por campo.')
    p.add_argument('--salida',type=Path)
    q=p.parse_args()
    informe=resumen(q.carpeta,q.banco,not q.informar)
    if q.breve:informe=breve(informe)
    contenido=json.dumps(informe,ensure_ascii=False,indent=1)+'\n'
    if q.salida:q.salida.write_text(contenido)
    else:print(contenido)
