"""Desdoblar la arista del suelo junto al pie del paño. Se conservan las cotas del juego en los puntos de suelo del vuelo nuevo."""
from apoyo_jardin import *
def area(a,b,c):
    return float((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))
def bary(p,xyz):
    a,b,c=xyz
    d=area(a,b,c)
    assert d>1.e-10
    return np.array([area(p,b,c),area(a,p,c),area(a,b,p)])/d
def calcular(w,v,datos,t,propuesta):
    g=base_grid()
    ini=g.copy()
    for i,j,x,y,z0,z1 in propuesta['banda']['nodos']:
        assert abs(g[int(i),int(j)]-z0)<1.e-5
        g[int(i),int(j)]=z1
    muestras=w.xy[w.c2]
    prim=interp(ini,muestras)
    assert abs(prim-interp(g,muestras)).max()<1.e-6
    perfil=t['diseño']
    d=perfil['desplazamiento']
    ancho=perfil['semiancho']
    qmin=perfil['secciones'][0][0]
    # Se detiene antes del retorno alto Q16,886 R0,590. Su naturaleza queda abierta.
    qmax=16.20
    r0=d+ancho-.084
    assert .286<r0<.349
    ver=[];ids={};originales=[];aristas={};fuentes=[];caras=[];anclas=[]
    def nuevo(x,y,z,indice=-1):
        ind=len(ver);ver.append(np.array([x,y,z]));originales.append(indice)
        return ind
    def vert(a):
        if a not in ids:
            i,j=divmod(a,611)
            ids[a]=nuevo(.5*j-152.5,152.5-.5*i,g[i,j],a)
        return ids[a]
    def borde(a,b):
        aa,bb=sorted([a,b])
        if (aa,bb)in aristas:return aristas[aa,bb]
        x=ver[a];y=ver[b]
        u,v=(x[:2]-O)@N,(y[:2]-O)@N
        if (u-r0)*(v-r0)>=0:return None
        p=x+(y-x)*((r0-u)/(v-u))
        q=(p[:2]-O)@T
        if not qmin<q<qmax:return None
        estimacion=aplicar(np.array([max(q,4.)]),np.array([.56]),datos)[0]
        peso=np.clip(min((q-qmin)/.61,(qmax-q)/.63),0.,1.)
        # Recortar solo el exceso. La parte baja queda dentro del volumen del paño.
        z=p[2]+peso*min(0.,estimacion-p[2])
        k=nuevo(*p[:2],z)
        aristas[aa,bb]=k
        return k
    def dentro(f,p):
       return bary(p,[ver[i]for i in f])
    def procesar(tri):
        f=tuple(vert(a)for a in tri)
        cadena=[f]
        cortes=0
        for a,b in zip(f,f[1:]+f[:1]):
            k=borde(a,b)
            if k is None:continue
            cortes+=1
            g0=next(q for q in cadena if a in q and b in q)
            c=next(v for v in g0 if v not in (a,b))
            cadena.remove(g0);cadena.extend([(a,k,c),(k,b,c)])
        if cortes==0:return
        assert cortes<=2
        fuentes.append(tri)
        x=np.array([ver[j]for j in f])
        m=np.flatnonzero(((muestras>=x.min(axis=0)[:2])&(muestras<=x.max(axis=0)[:2])).all(axis=1))
        for i in m:
            p=muestras[i]
            if min(dentro(f,p))< -1.e-8:continue
            f0=max(cadena,key=lambda f:min(dentro(f,p)))
            coef=dentro(f0,p)
            assert min(coef)>-1.e-8
            z0=sum(u*ver[j][2]for u,j in zip(coef,f0))
            if abs(z0-prim[i])<1.e-6:continue
            assert min(coef)>1.e-7
            a,b,c=f0;k=nuevo(*p,prim[i])
            cadena.remove(f0);cadena.extend([(a,b,k),(b,c,k),(c,a,k)])
            anclas.append(k)
        assert abs(sum(area(*(ver[j]for j in h))for h in cadena)-.25)<1.e-9
        caras.extend(cadena)
    for i in range(181,224):
        for j in range(169,202):
            p=np.array([.5*j-152.5,152.5-.5*i])
            if abs((p-O)@N-r0)>.76:continue
            if (p-O)@T<qmin-.8 or (p-O)@T>qmax+.8:continue
            a=i*611+j;b=a+611;c=b+1;d=a+1
            procesar((a,b,d));procesar((b,c,d))
    idx=sorted({i for c in caras for i in c})
    dest={v:i for i,v in enumerate(idx)}
    nodos=np.array([ver[i]for i in idx])
    f=np.array([[dest[j]for j in c]for c in caras])
    deriva=np.array([originales[i]for i in idx])
    # Comprobar la cota de las muestras y la de una línea de control independiente del bisel.
    def interpolar(p):
        p=np.array(p)
        z=interp(g,p)
        revisados=np.zeros(len(p),bool)
        for q in f:
            a,b,c=nodos[q]
            u=b[:2]-a[:2];v=c[:2]-a[:2]
            s=area(a,b,c);assert s>1.e-9
            dx=p[:,0]-a[0];dy=p[:,1]-a[1]
            x=(dx*v[1]-dy*v[0])/s
            y=(dy*u[0]-dx*u[1])/s
            m=(x>=-1.e-9)&(y>=-1.e-9)&(x+y<=1.+1.e-9)
            z[m]=a[2]+x[m]*(b[2]-a[2])+y[m]*(c[2]-a[2])
            revisados|=m
        return z,revisados
    z,afecta=interpolar(muestras)
    error=abs(prim-z)
    assert error.max()<1.e-6
    q=np.arange(qmin+.61,qmax-.63,.025)
    # Línea a 1 cm de la cara exterior de la albardilla. No es una medición de campo.
    r=np.full_like(q,r0+.094)
    control=xy(q,r)
    ref=aplicar(np.maximum(q,4.),np.full_like(q,.56),datos)
    antes=interp(g,control)-ref;despues=interpolar(control)[0]-ref
    def analizar(w):
        p=datos_terreno(w);local=xy(p[:,0],p[:,1])
        return reporte(p,interpolar(local)[0]-p[:,2])
    resumen=entorno()
    resumen.update(estado='Ensayo separado del juego. Corte bajo la albardilla a 8,4 cm de la cara exterior prevista para interrumpir las diagonales que unen suelo alto y bajo. Se limita la cota de los nuevos vértices a la extrapolación de la cota baja a R 0,56 m. Se conserva el encuentro alto anómalo en el extremo.',
      metodo='Se subdividen caras sin mover esquinas. Las lecturas de suelo 2025 que cambiarían al cortar se insertan como anclas de su cota interpolada original. El control de perfil compara con el ajuste a 0,56 m, no con observaciones en la arista.',
      q_desde=float(qmin),q_hasta=qmax,r_corte=round(float(r0),6),n_cortes=len(aristas),n_anclas=len(anclas),
      control_2025=dict(n=len(muestras),en_caras=int(afecta.sum()),alterados=cta(error>1.e-6),maximo_abs_m=round(float(error.max()),8)),
      perfil=dict(q=[float(q.min()),float(q.max())],r=float(r[0]),antes=cuant(antes),despues=cuant(despues)),
      actual=analizar(w),anterior=analizar(v),columnas='Indices originales 611 por fila, -1 para puntos añadidos. Los puntos se expresan en XYZ local. Las caras se ordenan en sentido antihorario.',
      sustituye=np.array(fuentes),origenes=deriva,vertices=red(nodos,9),triangulos=f)
    resumen['fuentes'].update({n:sha(SAL/(n+'.json'))for n in ('Jardin','Terraza','Apoyo_jardin')})
    print('control',resumen['control_2025'],len(fuentes),len(ver),len(nodos),len(caras),len(anclas),len(aristas))
    print('perfil',resumen['perfil'])
    print('2018',resumen['anterior']['hueco'])
    return resumen
if __name__=='__main__':
    w,v=[situar(Vuelo(k))for k in (25,18)]
    datos=leer(SAL/'Jardin.json');t=leer(SAL/'Terraza.json');b=leer(SAL/'Apoyo_jardin.json')
    escribir('Canto.json',calcular(w,v,datos,t,b))

