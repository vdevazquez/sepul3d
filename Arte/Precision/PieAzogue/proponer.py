"""Empalme local experimental 0583/0584. Solo opera en esta carpeta y en memoria."""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
import shapely as sh
import json,csv,hashlib,math,sys
D=Path(__file__).resolve().parent
A=D.parents[1]
G=A/'Geometria'
N=A/'Nube'
B=A.parent/'BaseOriginal/Base_Sepulveda'
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def guardar(nombre,v):(D/nombre).write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def tabla(nombre,lista):
    with (D/nombre).open('w',newline='',encoding='utf-8-sig')as f:
        csv.writer(f,delimiter=';').writerows(lista)
def red(x):return round(float(x),6)
def stats(a):
    t=np.abs(a)
    return dict(n=int(t.size),mediana_m=red(np.median(t)),p95_m=red(np.quantile(t,.95)),maximo_m=red(np.max(t)))
obs=np.loadtxt(D/'Observaciones.csv',delimiter=';',skiprows=1)
clase2=obs[obs[:,3]==2,:3]
rx,ry,rz=clase2.T
kdt=cKDTree(clase2[:,:2])
parts=leer(B/'Volumenes_Catastro.json')
f={k:sh.Polygon(parts[k][1][0],parts[k][1][1:]) for k in (583,584)}
V=np.array([parts[584][1][0][0],parts[584][1][0][-1],parts[583][1][0][5],parts[583][1][0][4]])
# La distancia perpendicular de la esquina de 0584 al segmento catastral de 0583 es de 1,44 mm.
def frente(y): return np.interp(y,V[:,1],V[:,0])
calle=(rx>=frente(ry)-.15)&(rx<=8.22)&(rz>75.6)&(rz<77)
def plano(x,y,usar=calle):
    sel=usar&(abs(ry-y)<1.9)
    n=sel.sum();assert n>=12
    a=np.column_stack([np.ones(n),rx[sel]-x,ry[sel]-y])
    z=rz[sel]
    fit=least_squares(lambda v:a@v-z,[76.3,-.03,.08],loss='cauchy',f_scale=.025)
    assert fit.success
    return fit.x,sel
def contraste():
    fila=[['x','y','z','reserva','n_ajuste','z_estimada','diferencia']]
    informe={}
    # Prueba occidental. Omitir al completo la banda en X más próxima a la fachada.
    # No equivale a certificar la posición más próxima al muro, que sigue sin medir.
    for modo in ['banda_oeste','bandas_y']:
        probar=np.flatnonzero(calle&(ry>=64.54)&(ry<69.01)&((rx<5.55)if modo=='banda_oeste'else True))
        errores=[]
        for i in probar:
            usar=calle&(rx>=6.95 if modo=='banda_oeste'else np.floor(ry)!=np.floor(ry[i]))
            par,sel=plano(rx[i],ry[i],usar)
            errores.append(par[0]-rz[i])
            fila.append([*clase2[i],modo,sel.sum(),red(par[0]),red(errores[-1])])
        informe[modo]=stats(np.array(errores))
    tabla('Reserva.csv',fila)
    return informe
dem=np.array(leer(N/'suelo2025.json'))
mdt=np.array(leer(B/'MDT05.json'),dtype=float)-900
def indice(x,y):return round(305-2*y),round(305+2*x)
def xy(i,j):return (j-305)*.5,(305-i)*.5
def tri(p,d):
    x,y=np.asarray(p).T
    i,j=305-y*2,305+x*2
    a,b=i.astype(int),j.astype(int);u,v=i-a,j-b
    return np.where(u+v<=1,(1-u-v)*d[a,b]+u*d[a+1,b]+v*d[a,b+1],(u+v-1)*d[a+1,b+1]+(1-u)*d[a,b+1]+(1-v)*d[a+1,b])
def perimetro(k):
    puntos=[]
    for ring in parts[k][1]:
        for a,b in zip(ring,ring[1:]+ring[:1]):
            u=np.array(a);v=np.array(b)
            ts=[0]
            for a0,b0 in zip([*u,u[0]-u[1]],[*v,v[0]-v[1]]):
                if abs(a0-b0)>1e-8:
                    m=np.arange(math.ceil(min(a0,b0)*2),math.floor(max(a0,b0)*2)+1)*.5
                    ts.extend((m-a0)/(b0-a0))
            puntos.extend(u+np.array(ts)[:,None]*(v-u))
    return np.array(puntos)
def proyectar():
    vertices=[(x,y) for x,desde,hasta in [(3.,66.,68.),(3.5,65.,68.5)] for y in np.arange(desde,hasta+.01,.5)]
    # Comprobar la causa de la anomalía en los 13 nudos. Reproduce el peso del
    # MDT05 al haber perdido todos estos puntos el apoyo directo de clase 2.
    revisado=dem.copy()
    filas=[];apoyos=set()
    for x,y in vertices:
        i,j=indice(x,y)
        d,ids=kdt.query([x,y],14)
        med=np.median(rz[ids[:7]])
        valor=map_coordinates(mdt,[[(747.5-y)/5],[(747.5+x)/5]],order=1)[0]
        a=np.clip((3.5-d[0])/2.3,0,1);a=a*a*(3-2*a)
        assert d[0]>1.42 and abs(a*med+(1-a)*valor-dem[i,j])<.0055,(x,y,d[0],dem[i,j],med,valor)
        # Plano sobre el único lado bajo. Anclaje al primer nudo intacto oriental
        # en la misma Y. Se conserva la pendiente observada de través.
        (pred,grx,gry),sel=plano(x,y)
        apoyo=dem[indice(4,y)]
        corr=round(float(apoyo+(x-4)*grx),5)
        revisado[i,j]=corr;apoyos.update(np.flatnonzero(sel))
        filas.append(dict(i=i,j=j,x=x,y=float(y),antes=dem[i,j],ensayo=corr,cambio=red(corr-dem[i,j]),
           distancia_clase2=red(d[0]),vecinos_bajos=int(np.sum(rz[ids]<77)),mediana7=red(med),
           mdt05=red(valor),peso_mdt05=red(1-a),plano=red(pred),pendiente_x=red(grx),pendiente_y=red(gry),
           anclaje_x4=apoyo,n_suelo=int(sel.sum())))
    tabla('Vertices.csv',[list(filas[0].keys()),*[list(f.values()) for f in filas]])
    return revisado,filas,clase2[sorted(apoyos)]
def pieza(m):
    mod=np.argwhere(abs(m-dem)>.000001)
    cells=sorted({(int(i+a),int(j+b)) for i,j in mod for a in (-1,0)for b in (-1,0)})
    assert all(not(set(cells)&{tuple(k) for k in leer(p)['celdas']}) for p in (N/'Pie0584.json',N/'Borde.json'))
    union=sh.union_all([sh.box(*xy(i+1,j),*xy(i,j+1))for i,j in cells])
    assert union.geom_type=='Polygon' and union.area==.25*len(cells)
    interior=sh.covers(union,sh.points(obs[:,:2]))
    assert not np.any(interior&(obs[:,3]==2))
    assert np.max(abs(tri(clase2[:,:2],m)-tri(clase2[:,:2],dem)))==0
    idx={};vertices=[];caras=[]
    def num(i,j):
        if (i,j)not in idx:
            idx[i,j]=len(vertices)
            vertices.append([*xy(i,j),m[i,j]])
        return idx[i,j]
    for i,j in cells:
        a,b,c,d=num(i,j),num(i+1,j),num(i,j+1),num(i+1,j+1)
        for t in ((a,b,c),(b,d,c)):
            formas=np.array([vertices[k]for k in t])
            assert abs(sh.Polygon(formas[:,:2]).area-.125)<1.e-10
            # Separar las normales interiores para evitar que oscurezcan la calle.
            oculto=(formas[:,0]-frente(formas[:,1])).max()<-.015 and np.ptp(formas[:,2])>.25
            caras.append([*t,int(oculto)])
    externos=[]
    for k,(x,y,z)in enumerate(vertices):
        if sh.distance(sh.Point(x,y),union.boundary)==0:
            assert dem[indice(x,y)]==z
            externos.append(k)
    assert len(externos)+len(mod)==len(vertices)
    parche=dict(version=1,crs='EPSG:25830',origen=[437250,4572050,900],celdas=cells,vertices=vertices,triangulos=caras)
    info=dict(celdas=len(cells),area_m2=union.area,vertices=len(vertices),contorno=externos,caras=len(caras),ocultas=sum(t[3]for t in caras),
             nudos_interiores=int(len(mod)),clases_en_celdas={str(int(k)):int(sum(interior&(obs[:,3]==k)))for k in np.unique(obs[interior,3])},
             clase2_sin_cambio=len(clase2),apoyo_mas_proximo_al_parche_m=red(sh.distance(union,sh.points(clase2[:,:2])).min()))
    return parche,info
def evaluar():
    m,filas,pares=proyectar()
    patch,base=pieza(m)
    apoyo_previo=leer(G/'apoyos_2025.json')
    apoyo={};comparacion={}
    for k in (583,584):
        coords=perimetro(k)
        antes=tri(coords,dem);fin=tri(coords,m)
        previsto=float(math.floor((min(fin)-.15)*100)/100)
        apoyo[str(k)]=min(apoyo_previo[str(k)],previsto)
        comparacion[str(k)]=dict(minimo_anterior_m=red(min(antes)),minimo_nuevo_m=red(min(fin)),apoyo_anterior_m=apoyo_previo[str(k)],
           apoyo_propuesto_m=apoyo[str(k)],xy=coords[fin.argmin()].round(6).tolist())
    assert apoyo['584']==apoyo_previo['584']
    guardar('Apoyo0583.json',{'583':apoyo['583']})
    guardar('Pie0583.json',patch)
    archivos=[D/'Observaciones.csv',N/'suelo2025.json',N/'Pie0584.json',B/'MDT05.json',B/'Volumenes_Catastro.json',G/'apoyos_2025.json',G/'firmes.json']
    informe=dict(fecha='2026-12-14',origen_m=patch['origen'],crs=patch['crs'],pieza=base,apoyos=comparacion,ajuste=contraste(),clase2_ajuste=len(pares),
         sensibilidad_al_anclaje_m=stats(np.array([r['plano']-r['ensayo']for r in filas])),cambio_nudos_m=[min(v['cambio']for v in filas),max(v['cambio']for v in filas)],
         sha256={str(Path(__import__('os').path.relpath(p,D))):sha(p) for p in archivos+[D/'Pie0583.json',D/'Apoyo0583.json']})
    print(json.dumps(informe,indent=1,ensure_ascii=False));guardar('Control.json',informe)
if __name__=='__main__':evaluar()
