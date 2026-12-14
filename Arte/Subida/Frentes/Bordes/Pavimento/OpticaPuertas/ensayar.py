"""Control de incertidumbre de una restitución exclusivamente analítica.
Las posiciones en metros se refieren a orígenes distintos en las dos entradas.
"""
from optica import *
from perfiles import BANDAS_O,rayo,reconstruir
from observaciones import PUNTOS_O,PUNTOS_E
from geometria import plano,M
import json,hashlib,time
def red(x):return np.round(x,6).tolist()
def lectura():
    m=json.loads((ROOT/'Lectura.json').read_text())
    lineas={}
    for n,q in m.items():
        for i,f in q['lineas'].items():
            x=np.linspace(*f['x'],7)
            v=np.column_stack([x,f['ordenada_x240']+(x-240.)*f['pendiente']])
            lineas.setdefault(int(i),{})[int(n)]=v
    return lineas
def base_prueba(a):
    r={}
    o,t,n=plano(a.lado)
    for j,c in a.camaras.items():
        i,err,d=a.muestras[j]
        b=o+t*c.o[0]+n*c.o[1];u=M.suelo(b[None])[0]
        z=np.linalg.norm(err,axis=1)
        r[j]=dict(centro_sez=red(c.o),xyz=red(np.r_[b,c.o[2]]),altura_juego=red(c.o[2]-u),
            angulos=red(c.a),f=red(c.f),k=red(c.k),centro_px=red(c.c),
            error_n=len(z),med_p90_max_px=red(np.quantile(z,[.5,.9,1.])),
            direcciones_med_p90_max_px=red(np.quantile(abs(d),[.5,.9,1.])))
    return dict(camaras=r,controles={m:dict(fijacion=red(a.gcp[i]),ajustado=red(a.pts[i]),residuo_m=red(a.pts[i]-a.gcp[i]))for i,m in enumerate(a.ids[:a.nctrl])})
def reproyeccion(c,s,ez,medida):
    # El contacto se contrasta en la abscisa media de la porción observada.
    p1,p2=medida[0],medida[-1]
    p=(p1+p2)/2
    x=c.plano(p,1,ez[0])[0]
    q=c.proyectar(np.array([x,*ez]))
    return q[1]-p[1]-(p2[1]-p1[1])/(p2[0]-p1[0])*(q[0]-p[0])
def levante(a,mostrar=False):
    r=base_prueba(a)
    l=lectura()
    lineas=[]
    for i,d in sorted(l.items()):
        v,c,g=reconstruir(a,{n:p for n,p in d.items()if n in (25,28)},.50)
        pred={j:reproyeccion(a.camaras[j],.50,v,vv)for j,vv in d.items()if j in a.camaras}
        lineas.append(dict(id=i,ez=red(v),condicion=red(c),residuo_px={j:red(e)for j,e in pred.items()}))
    x=np.array([l['ez']for l in lineas])
    z=[lineas[i]['residuo_px'].get(41,0.)for i in range(1,7)]
    y=np.diff(x,axis=0)
    r.update(bordes=lineas,incrementos_ez=red(y),altura=red(x[6,1]-x[0,1]),fondo=red(x[1,0]-x[6,0]),
             sesgo_41_px=red(np.median(z)),error_relativo_41_px=red(np.max(abs(np.array(z)-np.median(z)))))
    if mostrar: print('Este',x.round(3).tolist(),np.round(z,2).tolist(),r['altura'],r['fondo'])
    return r
def poniente(a,mostrar=False):
    r=base_prueba(a)
    cruces={}
    for i,p in PUNTOS_O.items():
        u,ang=cruce(a.camaras,p)
        cruces[i]=dict(sez=red(u),paralaje=red(ang),error_px={j:red(np.linalg.norm(c.proyectar(u)-p[j]))for j,c in a.camaras.items()})
    extremos=np.array([cruces[q]['sez']for q in ['N umbral','S umbral']])
    perfil=extremos.mean(0)
    r.update(cruces=cruces,centro=red(perfil),ancho=red(np.linalg.norm(extremos[0]-extremos[1])))
    campos=[]
    for campo,v in BANDAS_O.items():
        vec,cond,G=reconstruir(a,v,perfil[0])
        z=(G[:,2]-G[:,0]*perfil[1])/G[:,1]
        campos.append(dict(id=campo,libre_ez=red(vec),condicion=red(cond),z_corte=red(z),z_medio=red(np.mean(z))))
    dif=np.array(campos[1]['z_corte'])-np.array(campos[2]['z_corte'])
    r.update(perfiles=campos,delta_frente_m=red(dif))
    if mostrar:print('Oeste',r['centro'],r['ancho'],r['delta_frente_m'])
    return r
def conjuntos(o,e,fix=False):
    # Focal y término radial compartidos por las cuatro tomas con igual EXIF.
    nn=len(o.res.x)
    def descomponer(x):
        y=x[nn:];return x[:nn],np.r_[y[:e.offS],x[o.offS:o.offS+2],y[e.offS:]]
    def evaluar(x):
        a,b=descomponer(x)
        return np.r_[o.residuo(a),e.residuo(b)]
    inicio=np.r_[o.res.x,e.res.x[:e.offS],e.res.x[e.offS+2:]]
    inicio[o.offS:o.offS+2]=(o.params[0]+e.params[0])/2
    sol=least_squares(evaluar,inicio,x_scale='jac',loss='soft_l1',f_scale=2.3,max_nfev=34)
    aa,bb=descomponer(sol.x)
    for a,x in ((o,aa),(e,bb)):
        a.camaras,a.params,a.pts=a.parametrizar(x)
        a.muestras=a.residuo(x,True)
    return sol.nfev
if __name__=='__main__':
    o=Ajuste('O').calcular()
    e=Ajuste('E').calcular()
    poniente(o,True);levante(e,True)
    print('joint',conjuntos(o,e))
    poniente(o,True);levante(e,True)
    print(o.params,e.params)
