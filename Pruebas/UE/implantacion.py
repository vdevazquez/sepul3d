"""Prueba de huella en planta de los actores y márgenes de uso. No ejecuta Chaos."""
from pathlib import Path
import math
import csv
import json
import io
import sys

root=Path(__file__).resolve().parents[2]
datos=root/'Content'/'Datos'
def leer(p): return json.loads(p.read_text(encoding="utf-8"))
partes=leer(root/'BaseOriginal'/'Base_Sepulveda'/'Volumenes_Catastro.json')
obs=leer(datos/'mobiliario_museo.json')+[o['puntos'] for n in ('trigo','lotes') for o in leer(datos/f'mobiliario_{n}.json')]
vanos=leer(root/'Arte'/'Geometria'/'azogue_pies.json')
coordenadas=leer(datos/'lugares.json')
control=leer(datos/'control.json')
huellas=[(n,r) for n,(_,r) in enumerate(partes) if n!=591]
huellas+=[(591,[r]) for r in vanos]+[(10000+i,[r]) for i,r in enumerate(obs)]
vuelo=leer(datos/'objetos_pnoa.json')
def segmento(p,a,b):
    x,y=p
    u,v=b[0]-a[0],b[1]-a[1]
    if not (u or v): return math.dist(a,p)
    t=max(0,min(1,((x-a[0])*u+(y-a[1])*v)/(u*u+v*v)))
    return math.hypot(x-a[0]-t*u,y-a[1]-t*v)
def cerca(p):
    minimo=(1e9,None)
    x,y=p
    for n,r in huellas:
        dentro=False
        for pol in r:
            for a,b in zip(pol,pol[1:]+pol[:1]):
                if (a[1]>y)!=(b[1]>y) and x < a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]):
                    dentro=not dentro
                minimo=min(minimo,(segmento(p,a,b),n))
        if dentro: return -minimo[0],n
    for i,o in enumerate(vuelo):
        if o['conflicto']: continue
        a=math.radians(o['azimut'])
        dx=x-o['x']
        dy=y-o['y']
        if o['tipo']=='vehiculo':
            l=abs(math.sin(a)*dx+math.cos(a)*dy)-o['largo']*.5
            w=abs(math.cos(a)*dx-math.sin(a)*dy)-o['ancho']*.5
            d=math.hypot(max(0,l),max(0,w))+min(0,max(l,w))
        else:
            d=math.hypot(dx,dy)-.195
        minimo=min(minimo,(d,20000+i))
    return minimo
if __name__=='__main__':
    pos=dict(coordenadas)
    pos['carro']=[56.8,-20.4]
    for i in range(7):
        pos['fila_'+str(i+1)]=[25.65-.82*i,-37.4-.39*i]
    for i in range(3):
        pos['reunida_'+str(i+1)]=[19-i*.8,1+i*.7]
    tabla=[]
    for id,p in pos.items():
        radio={'elvira':control['radioElvira'],'mula':control['radioMula'],'grano':0,'huellas':0,
               'corral':.94,'cuenta':.46,'puesto':.96,'carro':.94}.get(id,(.315 if id.startswith(('oveja','reunida')) else .257))
        dist,n=cerca(p)
        tabla.append([id,round(p[0],3),round(p[1],3),radio,n,round(dist,3),round(dist-radio,3)])
    f=io.StringIO()
    csvout=csv.writer(f,delimiter=';',lineterminator='\n')
    csvout.writerow(['objeto','este_local_m','norte_local_m','radio_ensayo_m','parte_o_mueble','distancia_centro_m','holgura_m'])
    csvout.writerows(tabla)
    dest=Path(__file__).with_name('implantacion.csv')
    if '--comprobar' in sys.argv: assert dest.read_text(encoding='utf-8')==f.getvalue()
    else: dest.write_text(f.getvalue(),encoding='utf-8')
    print(f"{len(tabla)} posiciones. Menor holgura radial en planta frente a las huellas de laboratorio {min(t[-1] for t in tabla):.3f} m.")
    for t in tabla:
        if t[-1]<0:print('Conflicto de referencia',t)
    assert min(t[-1] for t in tabla)>0
    hitos=[]
    caminantes=[]
    for f in sorted((root/'Pruebas'/'Mision'/'Partidas').glob('[0-9][0-9]_*.json')):
        d=leer(f)
        s=d['s']
        objetivos=['lope','sol','lope','ines','corral','ines','ines','ines','ines']
        i=int(f.name[:2])
        objetivo=objetivos[i-1]
        conjunto=[d.get('rondaLope'),*(d.get('paseo') or [None,None])]
        presente=d['rondaLope']['p'] if objetivo=='lope' and d.get('rondaLope') else pos[objetivo]
        assert math.dist(d['p'],presente)<=control['alcance']
        for k,r in zip(('lope','vecino','vecina'),conjunto):
            if not r:continue
            q=r['p']
            dist,n=cerca(q)
            h=dist-.257
            mp=math.dist(d['p'],q)-.257-control['radioElvira']
            mm=math.dist(d['m'],q)-.257-control['radioMula']
            assert min(h,mp,mm)>=-.0005
            caminantes.append([i,k,round(q[0],5),round(q[1],5),n,round(h,4),round(mp,4),round(mm,4)])
        for k,r in [('p',control['radioElvira']),('m',control['radioMula'])]:
            p=d[k]
            distancia,n=cerca(p)
            h=distancia-r
            assert h>0
            hitos.append([i,k,round(p[0],5),round(p[1],5),n,round(h,4),objetivo if k=='p' else '',
                round(math.dist(p,presente),4) if k=='p' else ''])
    assert len(hitos)==18
    buf=io.StringIO()
    out=csv.writer(buf,delimiter=';',lineterminator='\n')
    out.writerow(['punto','objeto','este_local_m','norte_local_m','obstaculo','holgura_m','interaccion','distancia_m'])
    out.writerows(hitos)
    archivo=Path(__file__).with_name('puntos.csv')
    if '--comprobar' in sys.argv:assert archivo.read_text(encoding='utf-8')==buf.getvalue()
    else:archivo.write_text(buf.getvalue(),encoding='utf-8')
    print(f'Puntos · 18 apoyos estáticos. Holgura mínima {min(o[5] for o in hitos):.3f} m en planta. Nueve objetivos dentro del radio de conversación.')
    buf=io.StringIO()
    out=csv.writer(buf,delimiter=';',lineterminator='\n')
    out.writerow(['punto','objeto','este_local_m','norte_local_m','obstaculo','holgura_m','margen_elvira_m','margen_mula_m'])
    out.writerows(caminantes)
    archivo=Path(__file__).with_name('paseantes.csv')
    if '--comprobar' in sys.argv:assert archivo.read_text(encoding='utf-8')==buf.getvalue()
    else:archivo.write_text(buf.getvalue(),encoding='utf-8')
    print(f'Lope y viandantes en PUN2 · {len(caminantes)} posiciones cotejadas, holgura mínima de {min(min(k[-3:]) for k in caminantes):.4f} m en planta.')

    # Los dos primeros campos son el ID del ensayo de huellas y el origen
    # de la pieza. Coordenadas ENU en m. Una cota de base -1000 indica
    # que cada vértice de base se apoya en una vertical de terreno distinta.
    muebles=[{'puntos':p,'alto':a} for p,a in zip(leer(datos/'mobiliario_museo.json'),(.75,.55,1.20),strict=True)]
    muebles+=leer(datos/'mobiliario_trigo.json')+leer(datos/'mobiliario_lotes.json')
    assert [o['puntos'] for o in muebles]==obs
    archivo=Path(__file__).with_name('prismas.txt')
    filas=[str(len(muebles))]
    for j,o in enumerate(muebles):
        inferior=o.get('Zinferior',-1000)
        alto=o['Zsuperior']-inferior if 'Zsuperior' in o else o['alto']
        filas.append(' '.join(map(str,[10000+j,o.get('lote',0),len(o['puntos']),inferior,alto,
                                        *(v for p in o['puntos'] for v in p)])))
    contenido='\n'.join(filas)+'\n'
    if '--comprobar' in sys.argv:assert archivo.read_text(encoding='ascii')==contenido
    else:archivo.write_text(contenido,encoding='ascii')
