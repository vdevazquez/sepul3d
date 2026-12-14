"""Filtro de superficie con controles separados y una reserva final.
No se descarta un eco por su diferencia con la malla. Se exige soporte espacial
local en las observaciones de ajuste y se contabilizan TODOS los discrepantes.
"""
from datos import *
from collections import Counter
import math,sys,csv
sys.path.insert(0,str(a/'Geometria/Techos'))
from metodo_cubiertas import triangulate,pred,validation
def separacion(i,pts):
    rng=np.random.default_rng(128013+i)
    k=rng.permutation(len(pts))
    h=max(5,round(len(k)*.15))
    return k[2*h:],k[:h],k[h:2*h]
def soporte(ref,consultas,umbral=4):
    # Queda excluida la consulta a sí misma por la condición d > 1 cm.
    d,idx=cKDTree(ref[:,:2]).query(consultas[:,:2],min(22,len(ref)))
    dz=ref[idx,2]-consultas[:,2,None]
    vecinos=(d<=1.27)&(d>.01)
    mismo=vecinos&(abs(dz)<.18+.76*d)
    encima=vecinos&(dz>.26+.77*d)
    n=mismo.sum(axis=1)
    return (n>=umbral)&(n>=vecinos.sum(axis=1)*.52)&(encima.sum(axis=1)<=np.maximum(2,n*.36))
def estimar(i,p,pts):
    if p.area<5.0:return 'área escasa'
    if np.max(np.abs(p.bounds))>747.49:return 'borde'
    if len(pts)<max(30,.8*p.area):return 'soporte insuficiente'
    if not p.is_valid:return 'huella no simple'
    t1,t2,t3=separacion(i,pts)
    ajuste=pts[t1]
    sel=soporte(ajuste,ajuste)
    anclajes=ajuste[sel]
    if len(anclajes)<18 or np.mean(sel)<.76:return 'varios estratos o sin apoyo'
    if np.ptp(np.percentile(anclajes[:,2],[5,95]))>7:return 'varios niveles'
    v,t,l=triangulate(p,1.71)
    z,d=pred(v,anclajes)
    if np.percentile(d,95)>1.99 or d.max()>2.76:return 'borde sin apoyo'
    if np.max(np.ptp(z[t],axis=1))>2.25:return 'cambio brusco'
    if min(z-altura(v))<.55:return 'cerca del suelo'
    # La densidad y el relieve deben ser compatibles con un manto local.
    # El salto entre cambios pequeños se conserva aunque el color sea distinto.
    V=np.c_[v,z]
    en=soporte(ajuste,pts[t2])
    if sum(en)<4 or np.mean(en)<.66:return 'prueba sin soporte'
    err=validation(V,t,pts[t2])
    if np.median(err[en])>.125 or np.percentile(err[en],95)>.46 or max(err[en])>1.16:return 'residuo de superficie'
    if (err>1.4).mean()>.17:return 'pérdida de otra superficie'
    base=abs(pts[t2,2]-alturas[i][1])
    if np.median(err[en])>np.median(base[en])+.02 and np.percentile(err[en],95)>np.percentile(base[en],95)+.03:return 'sin mejora'
    return v,t,l,z,d,err,en,t3,ajuste,t1[sel]
def procesar(muestras,out):
    nube=leer_muestras(muestras)
    obtener=construir(nube)
    activas=dominio()
    resultado=[];lotes=[];viejo=[];nuevo=[];malla=[];areas=[];totales=[];todos=[];otros=[]
    for i,(pisos,anillos) in enumerate(partes):
        p=huella(i)
        if i%100==0:print(i,len(lotes),flush=True)
        if i in activas:
            resultado.append([i,'estudio existente',round(p.area,3)]+['']*13)
            continue
        pts,col,pasada=obtener(p)
        totales.append(p.area)
        q=estimar(i,p,pts)
        if isinstance(q,str):
            resultado.append([i,q,round(p.area,3),len(pts)]+['']*12)
            continue
        v,t,l,z,d,e,en,test,train,usados=q
        xyz=np.c_[v,z]
        ok=soporte(train,pts[test])
        er=validation(xyz,t,pts[test]);ref=np.abs(pts[test,2]-alturas[i][1])
        viejo.extend(ref[ok]);nuevo.extend(er[ok]);todos.extend(er);otros.extend(ref)
        piso=min(alturas[i][0],min(altura(v))-1)
        rgb=np.rint(np.percentile(col[usados],58,axis=0)).astype(int)
        lotes.append(i)
        areas.append(p.area)
        malla.append(dict(parte=i,xyz=xyz.round(5).tolist(),caras=t.tolist(),borde=l.tolist(),piso=round(piso,4),color=rgb.tolist()))
        r=lambda a:round(float(a),4)
        control=[r(np.median(ref[ok])),r(np.median(er[ok])),r(np.percentile(er[ok],95)),r(max(er[ok]))] if np.any(ok) else ['']*4
        resultado.append([i,'candidata',round(p.area,3),len(pts),r(np.percentile(d,95)),r(np.percentile(e[en],95)),len(er),int(sum(ok)),*control,r(max(er)),int((er>1.4).sum()),len(v),len(t)])
    (out/'Mallas.json').write_text(json.dumps(malla,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')
    with (out/'Control.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';')
        w.writerow('parte resultado area_m2 ecos p95_distancia_m p95_calibracion_m reserva con_soporte mediana_plano_m mediana_malla_m p95_malla_m max_malla_m max_todos_m fuera_140cm vertices triangulos'.split())
        w.writerows(resultado)
    info={'muestras':sha(muestras),'mallas':sha(out/'Mallas.json'),'estados':dict(Counter(l[1] for l in resultado)),
        'densidad_minima':.8,'superficie_candidatas_m2':round(sum(totales),2),'superficie_seleccion_m2':round(sum(areas),2),
        'nuevas':len(lotes),'vertices':sum(len(q['xyz']) for q in malla),'triangulos_faldon':sum(len(q['caras']) for q in malla),
        'prueba_todo_plano_m':stats(otros),'prueba_todo_malla_m':stats(todos),'prueba_soporte_plano_m':stats(viejo),'prueba_soporte_malla_m':stats(nuevo),
        'advertencia':'Candidatas previas a la decisión de publicación. Reserva interna de clase 6 del propio vuelo. El apoyo local distingue los ecos compatibles con cubiertas. También se informa de todas las muestras. No mide precisión externa ni acredita la forma de una fachada.'}
    escribir(out/'Informe.json',info)
    print(json.dumps(info,ensure_ascii=False,indent=2))
if __name__=='__main__':
    origen,dst=map(Path,sys.argv[1:3]);dst.mkdir(exist_ok=True,parents=True)
    procesar(origen,dst)
