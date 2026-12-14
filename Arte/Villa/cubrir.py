"""Evaluación por huella con controles separados de calibración y de comprobación.
Solo se actúa sobre las partes sin sustitución ni estudio de fachada activos.
La selección se hace sin mirar el conjunto de comprobación.
"""
from datos import *
from collections import Counter
import math,sys,csv
sys.path.insert(0,str(a/'Geometria/Techos'))
from metodo_cubiertas import triangulate,pred,validation
def malla(pol,paso):
    return triangulate(pol,paso)
def reserva(i,pts):
    rng=np.random.default_rng(6250337+i)
    k=rng.permutation(len(pts))
    h=max(4,round(len(k)*.15))
    return k[2*h:],k[:h],k[h:2*h]
def z_simple(vertices,pts):
    return pred(vertices,pts)
def seleccionar(i,p,pts):
    if p.area<6.2:return 'menos de 6,2 m²'
    if np.max(np.abs(p.bounds))>747.49:return 'borde'
    if len(pts)<max(36,.8*p.area):return 'soporte insuficiente'
    if np.ptp(np.percentile(pts[:,2],[5,95]))>7:return 'varios niveles'
    if not p.is_valid:return 'huella no simple'
    v,t,l=malla(p,1.88)
    z0=alturas[i][1]
    train,cal,prueba=reserva(i,pts)
    z,d=z_simple(v,pts[train])
    if np.percentile(d,95)>2.02 or d.max()>2.95:return 'sin apoyo cerca del borde'
    estimada=validation(np.c_[v,z],t,pts[cal])
    if np.median(estimada)>.23 or np.percentile(estimada,95)>.8:return 'ajuste insuficiente'
    if max(estimada)>2.25:return 'muestra aislada'
    ref=abs(pts[cal,2]-z0)
    if np.median(estimada)>np.median(ref)+.02 and np.percentile(estimada,95)>np.percentile(ref,95)+.05:return 'sin mejora'
    if np.max(np.ptp(z[t],axis=1))>2.65:return 'cambio brusco'
    if min(z-altura(v))<.55:return 'cerca del suelo'
    # El ajuste se congela con los datos anteriores. La segunda reserva se lee al final.
    return v,t,l,z,d,estimada,prueba
def procesar(muestras,out):
    nube=leer_muestras(muestras)
    obtener=construir(nube)
    activas=dominio()
    resultado=[];lotes=[];viejo=[];nuevo=[];malla=[];areas=[];totales=[]
    for i,(pisos,anillos) in enumerate(partes):
        p=huella(i)
        if i%100==0:print(i,len(lotes),flush=True)
        if i in activas:
            resultado.append([i,'estudio existente',round(p.area,3)]+['']*10)
            continue
        pts,col,pasada=obtener(p)
        totales.append(p.area)
        q=seleccionar(i,p,pts)
        if isinstance(q,str):
            resultado.append([i,q,round(p.area,3),len(pts)]+['']*9)
            continue
        v,t,l,z,d,e,test=q
        xyz=np.c_[v,z]
        er=validation(xyz,t,pts[test]);ref=np.abs(pts[test,2]-alturas[i][1])
        viejo.extend(ref);nuevo.extend(er)
        piso=min(alturas[i][0],min(altura(v))-1)
        rgb=np.rint(np.percentile(col,58,axis=0)).astype(int)
        lotes.append(i)
        areas.append(p.area)
        malla.append(dict(parte=i,xyz=xyz.round(5).tolist(),caras=t.tolist(),borde=l.tolist(),piso=round(piso,4),color=rgb.tolist()))
        resultado.append([i,'seleccionada',round(p.area,3),len(pts),round(float(np.percentile(d,95)),3),round(float(np.percentile(e,95)),3),len(er),round(float(np.median(ref)),4),round(float(np.median(er)),4),round(float(np.percentile(er,95)),4),round(float(max(er)),4),len(v),len(t)])
    (out/'Mallas.json').write_text(json.dumps(malla,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')
    with (out/'Control.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';')
        w.writerow('parte resultado area_m2 ecos p95_distancia_m p95_calibracion_m reserva mediana_plano_m mediana_malla_m p95_malla_m max_malla_m vertices triangulos'.split())
        w.writerows(resultado)
    info={'muestras':sha(muestras),'mallas':sha(out/'Mallas.json'),'estados':dict(Counter(l[1] for l in resultado)),
        'densidad_minima':.8,'superficie_candidatas_m2':round(sum(totales),2),'superficie_seleccion_m2':round(sum(areas),2),
        'nuevas':len(lotes),'vertices':sum(len(q['xyz']) for q in malla),'triangulos_faldon':sum(len(q['caras']) for q in malla),
        'prueba_plano_m':stats(viejo),'prueba_malla_m':stats(nuevo),
        'advertencia':'Reserva interna de la clase 6 del propio vuelo. No mide precisión externa ni acredita la forma de una fachada.'}
    escribir(out/'Informe.json',info)
    print(json.dumps(info,ensure_ascii=False,indent=2))
if __name__=='__main__':
    origen,dst=map(Path,sys.argv[1:3]);dst.mkdir(exist_ok=True,parents=True)
    procesar(origen,dst)
