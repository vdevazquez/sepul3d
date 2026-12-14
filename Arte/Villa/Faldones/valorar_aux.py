"""Control separado de la forma y la distancia a todos los ecos de clase 6."""
from complemento import *
from envolvente import distancia3d
from decodificar import caras
import csv
def calificar(id,entrada,tabla,pts):
    if not len(pts):return
    v,t,l=[np.array(entrada[k])for k in ('xyz','caras','borde')]
    orig=abs(alturas[id][1]-pts[:,2])
    dif=abs(evaluar_malla(v,t,pts))
    geom=caras((v,t,l,entrada['piso'],None))
    if entrada.get('medianeras'):geom=np.concatenate([geom,v[np.array(entrada['medianeras'])]])
    d=distancia3d(geom,pts)
    assert np.all(d<=dif+.0002)
    sel=np.argmax(d)
    tabla.extend([[id,*p,o,x,y]for p,o,x,y in zip(pts,orig,dif,d)])
    return dict(n=len(pts),primitiva=stats(orig),vertical=stats(dif),espacial=stats(d),punto_mayor_distancia_m=pts[sel].round(4).tolist(),
        peor_z=pts[int(dif.argmax())].round(4).tolist(),n_mayores_1m=int((d>1).sum()),distancia_mas_media=round(float(np.mean(d)),5))
def compendio(tabla):
    if not tabla:return dict(n=0)
    m=np.asarray(tabla)
    return dict(n=len(tabla),partes=int(len(np.unique(m[:,0]))),primitiva=stats(m[:,4]),vertical=stats(m[:,5]),espacial=stats(m[:,6]),
      mayores_1m=int(sum(m[:,6]>1)),mayores_20cm=int(sum(m[:,6]>.2)),peor_espacial_m=m[m[:,6].argmax()].round(4).tolist(),
      peor_vertical_m=m[m[:,5].argmax()].round(4).tolist())
def validar(origen,destino):
    datos=leer(destino/'Mallas.json')
    muestras=np.load(origen/'Nuevas.npz');ind=np.load(origen/'Anteriores.npz')
    aux=np.load(origen/'Auxiliares.npz');serie=[]
    act=[];hist=[];registro=[];s=0;c=Counter()
    for e in datos:
        i=e['parte']
        todas=muestras[str(i)][:,:3];historicas=ind[str(i)][:,:3]
        a,b,v=separacion(i,todas)
        t=todas[v]
        def contrastar(registro_total,q,nom):
            return calificar(i,e,registro_total,q)
        s+=huella(i).area
        t1=contrastar(act,t,'reserva')
        t2=contrastar(hist,historicas,'independiente')
        ad=aux[str(i)][:,:3]
        q1=contrastar(serie,ad[separacion(i+4093,ad)[2]],'auxiliar')
        if t1 and t1['espacial']['mediana']>t1['primitiva']['mediana']:c['mediana3d_actual_peor']+=1
        if t2 and t2['espacial']['mediana']>t2['primitiva']['mediana']:c['mediana3d_anterior_peor']+=1
        registro.append(dict(id=i,prueba=t1,segunda=t2,auxiliar=q1))
    r=dict(fuente='Retornos de clase 6 dentro de la planta catastral a más de 20 cm del perímetro y los patios. Coordenadas en metros locales.',partes=len(datos),
        m2=round(s,3),triangulos=sum(len(e['caras'])for e in datos),muros_interiores=sum(len(e.get('medianeras',[]))for e in datos),vertices=sum(len(e['xyz'])for e in datos),
        nombre_columnas_puntos_mayores='parte, este, norte, altura, discrepancia vertical anterior, discrepancia vertical nueva, distancia espacial nueva',
        reserva=compendio(act),segunda=compendio(hist),auxiliar=compendio(serie),balance=c)
    escribir(destino/'Prueba.json',r)
    escribir(destino/'PruebaPorParte.json',registro)
    print(r['partes'],r['m2'],r['triangulos'])
    for k in ('reserva','segunda','auxiliar'):
        print(k,r[k])
    print(c)
if __name__=='__main__':validar(*map(Path,sys.argv[1:3]))
