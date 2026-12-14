"""Marcos de los dos bloques en el Castrón. U recorre cada fachada
hacia el norte. V sale a la plaza, Z es la elevación menos 900 metros.
"""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
ruta=Path(__file__).resolve().parent
sys.path.insert(0,str(ruta.parent))
from cuerpos import *
from scipy.optimize import least_squares
from superficie import separacion,validation
from envolvente import distancia3d
grupos={'Impares':(436,437),'Pares':(434,435)}
def marco(k):
    par=grupos[k]
    partes2=[huella(i)for i in par]
    p=unary_union(partes2)
    # Direcciones INSPIRE 1,3 y 2,4. Las dos casas de cada lado son colindantes.
    assert p.geom_type=='Polygon'
    a,b,c=(np.array(t)for t in (([[-93.64,540.23],[-91.7,556.7],[-89.82,572.57]]) if k=='Impares' else [[-76.29,537.82],[-74.36,554.07],[-72.46,570.01]]))
    d=c-a
    giro=np.array([d, [d[1],-d[0]]])/np.linalg.norm(d)
    f=1 if k=='Impares' else -1
    giro[1]*=f
    def uv(q):return (np.array(q)[...,:2]-a)@giro.T
    def en(q):return np.array(q)[...,:2]@giro+a
    return par,p,uv,en,(a,b,c)
def nube(archivo):
    q=leer_muestras(Path(archivo))
    mask=(q['E']>-116000)&(q['E']< -56000)&(q['N']>520000)&(q['N']<585000)
    x=q[mask]
    return np.c_[np.column_stack([x[k]for k in ('E','N','Z')])*.001,x['clase']]
def referencia(archivo):
    import laspy
    assert sha(archivo)==leer(ruta.parent/'Vegetacion/Historico.json')['files'][1]['sha256']
    d=[]
    with laspy.open(archivo)as src:
        for buf in src.chunk_iterator(600000):
            x=np.asarray(buf.x)-437250;y=np.asarray(buf.y)-4572050
            c=np.asarray(buf.classification)
            m=(abs(x+85)<29)&(abs(y-555)<29)&(np.asarray(buf.withheld)==0)&((c==6)|(c==2))
            if m.any():d.append(np.c_[x[m],y[m],np.asarray(buf.z)[m]-900,c[m]])
    return np.concatenate(d)
def cuatro(c,p):
    return (np.c_[p[:,0]-16,p[:,1]+4,np.ones(len(p))] @ c.reshape(-1,3).T).min(axis=1)
def cubierta_castron(k,actual,anterior):
    ids,pol,uv,en,(a,b,c)=marco(k)
    P=pol.buffer(-.2)
    def muestra(Y):
        idx=(Y[:,3]==6)&contains_xy(P,*Y[:,:2].T)
        return Y[idx,:3]
    Q=muestra(actual)
    X=np.c_[uv(Q),Q[:,2]]
    R=muestra(anterior)
    t,b2,v=separacion(ids[0],Q)
    g=89.174 if k=='Impares' else 89.045
    inicial=np.array([[.0,.326,g],[.0,-.331,g],[.328,.0,g+.328*12.03],[-.335,.0,g+.335*12.46]])
    def diferencia(c):
        return cuatro(c,X[t])-X[t,2]
    sol=least_squares(diferencia,inicial.ravel(),loss='cauchy',f_scale=.057)
    assert sol.success
    planos=sol.x.reshape(-1,3)
    def cruce(i,j,k):
        m=np.stack((planos[i]-planos[j],planos[k]-planos[j]))
        return np.linalg.solve(m[:,:2],-m[:,2])+[16,-4]
    lineas=[]
    sur,norte=cruce(0,1,2),cruce(0,1,3)
    # Un corte diagonal completo por cada limatesa asegura que todos los
    # cambios de pendiente queden presentes al triangular el multipolígono.
    from itertools import combinations
    for i,j in combinations(range(4),2):
        if i>=2:continue
        n=planos[i]-planos[j]
        p=[16,-4]-n[:2]*n[2]/(n[:2]@n[:2])
        r=np.array([-n[1],n[0]])/np.linalg.norm(n[:2])
        lineas.append(LineString(en([p+39*r,p-39*r])))
    mall=cubierta(pol,lambda xy:cuatro(sol.x,uv(xy)),lineas)
    z=validation(np.array(mall['puntos']),np.array(mall['tri']),Q)
    assert abs(z-abs(cuatro(sol.x,X)-X[:,2])).max()<.00006
    piso=74.771
    E=triangulos(mall,piso)
    def control(q):
        e=validation(np.array(mall['puntos']),np.array(mall['tri']),q)
        d=distancia3d(E,q)
        return dict(vertical_m=stats(e),envolvente_m=stats(d),
           peor_vertical=q[e.argmax()].round(3).tolist(),peor_espacial=q[d.argmax()].round(3).tolist())
    info=dict(ids=ids,area_m2=round(pol.area,5),base=piso,
       marco=[a.tolist(),b.tolist(),c.tolist()],orientacion=1 if k=='Impares'else -1,
       planos=planos.round(9).tolist(),cumbrera=np.c_[en([sur,norte]),cuatro(sol.x,np.array([sur,norte]))].round(6).tolist(),
       reservo=ids[0],entrenamiento=len(t),control=control(Q[b2]),prueba=control(Q[v]),con_los_anteriores=original(Q[v],ids),
       segunda_cobertura=control(R),malla=mall)
    return info
def elaborar(actual,anterior,out):
    d=dict(SRC='ETRS89 / UTM 30N',origen=[437250,4572050,900],
       procedimiento='Huella de DGC. Cuatro faldones por bloque, medidos con la clase 6 del vuelo de 2025 y comparados con todos los retornos de la misma clase en 2017, a más de 20 cm del perímetro conjunto. Los ecos de paredes y remates figuran en las estadísticas. La inspección general intervino al elegir el tipo de tejado. Conservar los residuos altos y las alternativas anteriores.',
       marco='Los planos se evalúan en (U-16,V+4,1), con U en la dirección del frente de sur a norte y V hacia la plaza. Ver ajuste.py y los dos extremos del frente.',
       bloques={k:cubierta_castron(k,actual,anterior)for k in grupos})
    for k,i in d['bloques'].items():print(k,i['planos'],i['prueba'],i['segunda_cobertura'])
    escribir(out/'Cubiertas.json',d)
if __name__=='__main__':elaborar(nube(sys.argv[1]),referencia(Path(sys.argv[2])),ruta)

