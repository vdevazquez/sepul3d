"""Presencia angular de los pasos a 35 cm hacia el interior de la galería."""
from pies import *
from Presencia import ensayo as e
import subprocess,tempfile,ctypes
def objetivo(arco,zona):
    a,t,n=[np.array(arco[k])for k in ('A','T','N')]
    L=arco['L']
    xmin=max((np.array(zona[arco['izq']]['pie_xy'])-a)@t)+.08
    xmax=min((np.array(zona[arco['der']]['pie_xy'])-a)@t)-.08
    xs=np.linspace(xmin,xmax,1+int(np.ceil((xmax-xmin)/.10)))
    xy=a+t*xs[:,None]+.35*n
    z=suelo(xy)
    base=np.c_[xy,z+.15];techo=np.c_[xy,z+1.84]
    return np.concatenate([np.stack([base[:-1],base[1:],techo[:-1]],axis=1),
                           np.stack([techo[1:],techo[:-1],base[1:]],axis=1)])
def ver(mundo):
    zonas={q['clave']:q for q in leer(P/'Pilares.json')['pilares']}
    datos=leer(P/'Luces.json')['bocas']
    assert mundo.k.min()>=0
    meta=[]
    # Igual que el Atlas, sin peatones. Se identifican 12 cortinas virtuales delgadas.
    for i,r in enumerate(datos,1):
        g=objetivo(r,zonas)
        meta.append((g,np.full(len(g),-i,dtype=np.int32)))
    mundo.t=np.ascontiguousarray(np.concatenate([mundo.t,*[a for a,b in meta]]),dtype=np.float64)
    mundo.k=np.ascontiguousarray(np.concatenate([mundo.k,*[b for a,b in meta]]),dtype=np.int32)
    poses=[]
    for idx,(d,s,p,yaw,pitch) in enumerate(e.estaciones()):
        poses.append(dict(vista=('I'if d=='ida'else'V')+str(idx//2+1).zfill(2),grupo='eje',sentido=d,s=round(s,5),p=np.array(p),yaw=yaw,pitch=pitch))
    for name,p,yaw,pitch in e.camaras():poses.append(dict(vista=name,grupo='toma',sentido='',s='',p=np.array(p),yaw=yaw,pitch=pitch))
    # Barrido horizontal desde el mismo eje, con altura ocular de marcha, sin desplazar el punto.
    # Dos miradas por estación, fijadas a mitad de cada galería y con inclinación por cota.
    import math
    for sample in poses[:]:
        if sample['grupo']!='eje'or sample['sentido']!='ida':continue
        for letra,objetivos in [('N',datos[:7]),('S',datos[7:])]:
            q=np.mean([[*o['centro'],o['cota_rejilla_centro_m']+1.1]for o in objetivos],axis=0)
            dx,dy,dz=q-sample['p']
            poses.append(dict(vista=letra+sample['vista'][1:],grupo='giro',sentido=letra,s=sample['s'],p=sample['p'],yaw=math.atan2(dx,dy),pitch=math.atan2(dz,math.hypot(dx,dy))))
    vistas=[]
    w,h=960,540
    for pos in poses:
        i,d,c,f=mundo.ver(pos['p'],pos['yaw'],pos['pitch'],w,h,56,130)
        for j,q in enumerate(datos,1):
            ok=i==-j
            count=int(np.count_nonzero(ok))
            if count==0:continue
            rr,cc=np.where(ok)
            vistas.append(dict(boca=q['boca'],vista=pos['vista'],grupo=pos['grupo'],sentido=pos['sentido'],s_m=pos['s'],pixeles=count,pct_cuadro=round(count*100/(w*h),6),col_min=int(cc.min()),col_max=int(cc.max()),fila_min=int(rr.min()),fila_max=int(rr.max()),profundidad_media_m=round(float(np.mean(1/d[ok])),4)))
    ranking=[]
    for r in datos:
        ref=r['boca']
        reg={'boca':ref}
        for modo in ['eje','toma','giro']:
            co=[b for b in vistas if b['boca']==ref and b['grupo']==modo]
            g=max(co,key=lambda u:u['pixeles']) if co else None
            reg[modo]=dict(vistas_con_al_menos_16px=sum(t['pixeles']>=16 for t in co),maximo=g)
        ranking.append(reg)
        print(ref,tuple((h.get('vista'),h.get('pixeles')) for h in [(reg[p].get('maximo')or{})for p in ['eje','toma','giro']]))
    csvd('Vistas.csv',vistas)
    guardar('Visibilidad.json',dict(criterio='Ventana vertical de control desde 0,15 hasta 1,84 m por encima de la rasante, a 35 cm detrás del eje de apoyos, recortada a 8 cm de la basa. Proyección a 960 por 540 y 56 grados verticales, con ocultación por las fachadas, objetos GLB y terreno estáticos. Frenan la profundidad la muralla y el quiosco, sin simular actores, vehículos, vegetación o efectos del juego. Las ventanas se ensayan simultáneamente y se ocultan unas a otras. Giro orienta la mirada hacia la mitad de cada galería manteniendo las XY y el ojo a 1,65 m en cada estación del eje de inicio.',vistas=len(poses),origen=e.version,
          sha256={str(q.name):sha(q)for q in [e.opticas,G/'control_glb.json',G/'control_terreno.json',G/'Perfiles.csv',P/'Luces.json',P/'Pilares.json']},
          bocas=ranking))
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as cp:
        lib=Path(cp)/'proyeccion.so'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(e.base/'proyeccion.cpp'),'-o',str(lib)],check=True)
        mundo=e.Escena(ctypes.CDLL(str(lib)))
        e.mundo=mundo
        e.ver_banco()
        ver(mundo)
