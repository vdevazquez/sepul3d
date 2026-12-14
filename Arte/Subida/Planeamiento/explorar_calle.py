"""Cribado exploratorio de la vía principal. No genera peldaños ni propone conexiones.
Calcula dónde merecen la pena tomas y medidas de campo adicionales.
"""
import csv
from collections import Counter
import numpy as np
from scipy.cluster.hierarchy import linkage,fcluster
from datos_subida import *
from contrastar_subida import buscar,mejor,tendencia

# Intervalos con solape, escogidos después de explorar la nube disponible.
# No entran la primera rampa de cambio brusco ni la escalinata recta superior.
VENTANAS=[
 (4.5,13.85),(9.5,21.6),(14.8,25.9),(20.8,30.2),(25.1,35.5),
 (29.,39.5),(34.5,45.3),(39.8,50.3),(44.,55.7),(49.8,60.9),
 (54.6,65.6),(60.1,70.),(64.9,75.2),(70.,80.),(74.5,84.6),(77.5,88.25)
]
CENTROS=(-.5,.5,1.5)
ANGULOS=(-.4,-.2,0.,.2,.4)

def color(orto, sa,sb, q0):
    out=[]
    for year,xy,val in orto:
        s,e=local(xy,sa,sb).T
        k=(s>=sa)&(s<=sb)&(abs(e-q0)<=1)
        x=s[k]-(sa+sb)/2+83
        y=e[k]-q0+1.15
        A=tendencia(x,y)
        r=val[k]-A@np.linalg.lstsq(A,val[k],rcond=None)[0]
        out.append((year,s[k],e[k]-q0,r))
    return out

def evidencia(orto, pk, giro):
    p={}
    for year,s,e,r in orto:
        d=abs(s-pk-giro*e)
        cerca=d<.16
        lado=(d>.34)&(d<.68)
        p[year]=round(r[cerca].mean()-r[lado].mean(),2) if cerca.sum()>=4 and lado.sum()>=6 else None
    return p

def barrer(v, orto, sa,sb,q0,w):
    s,e=local(v[:,:2],sa,sb).T
    k=(s>=sa)&(s<=sb)&(abs(e-q0)<=1)&(v[:,5]==1)
    n=int(k.sum())
    item=dict(ventana=w,s_m=[sa,sb],centro_m=q0,n=n)
    if n<55:
        item['rechazo']='menos de 55 retornos simples'
        return item,[]
    x=s[k]-(sa+sb)/2+83
    y=e[k]-q0+1.15
    z=v[k,2]
    ensayos=buscar(x,y,z,giros=ANGULOS)
    score,t,b,rmse,g=mejor(ensayos)
    item.update(rmse_base_m=round(ensayos[0][3],5),rmse_cambios_m=round(rmse,5),k=len(t))
    if ensayos[0][3]>.10 or rmse>.045:
        item['rechazo']='dispersión vertical'
        return item,[]
    centros=t+(sa+sb)/2-83
    plantas=globales(centros,q0,sa,sb)
    pk=situar(plantas)[:,0]
    out=[]
    co=color(orto,sa,sb,q0)
    for i,c in enumerate(centros):
        # Controles de borde y de soporte local. Los tamaños solo sirven para cribar,
        # no son cotas constructivas ni se derivan de la anotación de OSM.
        if min(c-sa,sb-c)<.65 or not .045<=b[6+i]<=.24:
            continue
        d=s[k]-c-g[i]*(e[k]-q0)
        antes=int(np.sum((d<-.05)&(d>=-.65)))
        despues=int(np.sum((d>.05)&(d<=.65)))
        if min(antes,despues)<2:
            continue
        out.append(dict(ventana=w,franja_m=q0,pk_m=round(pk[i],4),ordenada_local_m=round(c,4),
                    XY_m=plantas[i].round(5),incremento_m=round(b[6+i],4),
                    coeficiente_oblicuo=round(g[i],2),apoyos=[antes,despues],
                    luz=evidencia(co,c,g[i])))
    item['con_apoyo_local']=len(out)
    return item,out

def agrupar(resultados, distancia=.80):
    """Enlace completo. Cada grupo cubre un intervalo longitudinal de hasta distancia."""
    arbol=linkage(np.array([r['pk_m'] for r in resultados])[:,None],method='complete')
    grupos=fcluster(arbol,distancia,criterion='distance')
    filas=[]
    for j in np.unique(grupos):
        ii=np.flatnonzero(grupos==j)
        g=[resultados[i] for i in ii]
        p=np.array([i['pk_m']for i in g])
        n_vent=len(set(i['ventana']for i in g))
        n_band=len(set(i['franja_m']for i in g))
        repeticiones=len(g)
        c={}
        for año in g[0]['luz']:
            luz=[r['luz'][año]for r in g if r['luz'][año] is not None]
            c[año]=round(np.median(luz),2) if luz else None
        n_luz=sum(1 for y in c.values() if y is not None and y>0)
        # Repetir el ajuste en ventanas parcialmente comunes no equivale a repetir el vuelo.
        confirma=n_vent>=2 and n_band>=2 and repeticiones>=3 and n_luz>=3
        filas.append(dict(pk_m=round(np.median(p),3),min_pk=round(np.min(p),3),max_pk=round(np.max(p),3),
             n_ventanas=n_vent,n_franjas=n_band,n_ajustes=repeticiones,ortos_contraste_positivo=n_luz,
             contraste_mediano_por_año=c,prioridad='contrastar' if confirma else 'incierta',
             indices_detecciones=ii))
    return sorted(filas,key=lambda r:r['pk_m'])

def resolver():
    v=suelo()
    orto=list(claridad())
    controles=[]
    datos=[]
    for w,(sa,sb) in enumerate(VENTANAS,1):
        for q0 in CENTROS:
            prueba,sol=barrer(v,orto,sa,sb,q0,w)
            controles.append(prueba)
            datos+=sol
    sensibilidad=[]
    for d in [.50,.65,.80,1.00]:
        filas=agrupar(datos,d)
        sensibilidad.append(dict(tolerancia_m=d,familias=len(filas),
            prioritarias=sum(r['prioridad']=='contrastar'for r in filas)))
    filas=agrupar(datos)
    guardar('Cribado.json',dict(
        aviso='Comparación exploratoria con ventanas solapadas, sin independencia entre ellas. Una familia puede mezclar cambios o partir uno en dos. Prohibido interpretarla como recuento o instrucción de modelado.',
        eje=292662915,resumen=sensibilidad,ensayos=controles,detecciones=datos,familias=filas))
    with (R/'Prioridades.csv').open('w',encoding='utf-8-sig',newline='')as f:
        wr=csv.writer(f,delimiter=';')
        campos=['pk_m','min_pk','max_pk','n_ventanas','n_franjas','n_ajustes','ortos_contraste_positivo','prioridad']
        wr.writerow(campos)
        for r in filas:
            wr.writerow([r[k]for k in campos])
    print('Pruebas, descartadas y detecciones',len(controles),sum('rechazo'in r for r in controles),len(datos))
    print(sensibilidad)
    print('Estaciones de inspección', [float(r['pk_m'])for r in filas if r['prioridad']=='contrastar'])

if __name__=='__main__':
    resolver()
