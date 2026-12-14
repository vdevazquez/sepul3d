"""Selección con control espacial independiente de la comparación vertical.
Los ecos bajos próximos a una fachada se miden contra la envolvente 3D.
No se toleran grupos densos alejados del modelo, incluso si su mediana es buena.
"""
from paredes import *
from envolvente import distancia3d
from decodificar import caras
def evaluar_control(i,p,d,nube,gr,fuente='2025',split=None):
    it,ic,_=split or separacion(i,nube)
    c=nube[it,:3];h=nube[ic,:3]
    comprobar(len(c)>=20 and p.area>4.7,'apoyos escasos')
    comprobar(np.max(np.abs(p.bounds))<747.49,'límite territorial')
    v,t,l,idx,areas,G,paredes=montaje(p,d)
    f=c[:,2]-evaluar_recortes(matriz(c),d)
    apoyo=abs(f)<.24
    comprobar(np.sum(apoyo)>=17 and np.mean(apoyo)>.69,'poco respaldo del ajuste')
    comprobar(max(abs(evaluar_malla(v,t,c)+f))<.022,'deriva al cuantificar')
    k=abs(evaluar_malla(v,t,h))
    m=soporte(c,h)
    comprobar(sum(m)>=max(4,len(h)*.51),'pocos controles con apoyo')
    comprobar(np.median(k[m])<.115 and np.mean(k[m]>.54)<.129 and np.percentile(k[m],86)<.301,'calibración vertical')
    comprobar(np.median(k[m])<np.median(abs(h[m,2]-alturas[i][1]))+.026,'sin avance')
    comprobar(np.mean(k<.38)>.655,'bajo apoyo en la calibración')
    xy=testigos(p)
    z=evaluar_recortes(matriz(xy),d)
    x=np.vstack([xy,v[:,:2]])
    eleva=suelo(gr,x)
    falta=np.r_[z,v[:,2]]-eleva
    comprobar(np.min(falta)>.38,'contacto con el terreno')
    d0=cKDTree(c[apoyo,:2]).query(x)[0]
    comprobar(max(d0)<2.57 and np.percentile(d0[:len(xy)],95)<1.76,'zona sin respaldo')
    pts=matriz(c)
    yh=evaluar_recortes(pts,d)
    for j in np.unique(idx):
        area=areas[idx==j].sum()
        if area>.7:
            cant=int(np.sum((abs(yh-pts@G[j])<.001)&apoyo))
            comprobar(cant>=max(2,area*.58),'faldón sin apoyo suficiente')
    piso=int(np.floor(min(float(eleva.min())-.48,float(alturas[i][0]))*100))/100
    color=np.rint(np.percentile(nube[it[apoyo],3:6],58,axis=0)).astype(int)
    # Contrastar las alturas divergentes desde todos los puntos de ajuste y
    # calibración. La prueba final no se consulta ni para mesurar el entorno.
    geom=caras((v,t,l,piso,None))
    if paredes:geom=np.concatenate([geom,v[np.array(paredes)]])
    puntos=np.vstack([h,c])
    diam=distancia3d(geom,puntos)
    alejados=puntos[diam>.61]
    maxc=int(max(cKDTree(alejados).query_ball_point(alejados,1.35,return_length=True)))if len(alejados)else 0
    comprobar(np.mean(diam<.76)>.929 and maxc<8,'grupo sin representar en 3D')
    comprobar(np.mean(diam[:len(h)]<.86)>.914 and np.median(diam[:len(h)])<.111,'control 3D')
    # Si hay altura no explicada en el interior debe estudiarse aparte.
    if len(alejados)>0:
        q=distance(points(alejados[:,:2]),p.boundary)>.72
        if q.any():
            c1=alejados[q]
            comprobar(max(cKDTree(c1[:,:2]).query_ball_point(c1[:,:2],1.28,return_length=True))<7,'eco interior')
    comprobar(max(abs(k-abs(evaluar_recortes(matriz(h),d)-h[:,2])))<.022,'deriva en la calibración')
    return dict(parte=i,xyz=v.tolist(),caras=t.tolist(),borde=l.tolist(),piso=piso,color=color.tolist(),faldon=idx.tolist(),
                medianeras=paredes),dict(parte=i,area=round(p.area,4),distancia_m=stats(d0),altura_minima_m=round(float(min(falta)),3),
        residuo_ajuste=stats(abs(f)),calibracion=stats(k),n_vertices=len(v),n_triangulos=len(t),n_paredes=len(paredes),planos=G.tolist(),
        regla=d,modo=fuente,control_3d=stats(diam[:len(h)]),ajuste_3d=stats(diam[len(h):]))
def modelos(origen,destino,carpeta,lista=None):
    destino.mkdir(exist_ok=True,parents=True)
    D=leer(origen/'C/Cuerpos.json')
    B=leer(origen/'B/Planos.json')
    gr=np.load(carpeta/'Cotas.npy')*.01
    m=[];audit=[];razones={};c=Counter();s=Counter()
    con=set(regar['parte']for regar in leer(origen/'B/Mallas.json'))
    with np.load(origen/'Nuevas.npz')as nube:
        for i in lista or regiones()[0]:
            p=huella(i)
            try:
                comprobar(str(i)in B,'sin planos')
                if str(i)in D:
                    datos=D[str(i)]
                else:datos={j:B[str(i)][j] for j in ('planos','grupos','forma')}
                cub,info=evaluar_control(i,p,datos,nube[str(i)],gr)
                m.append(cub);audit.append(info)
                k='ajustada';con.discard(i)
            except Aplazar as a:k=str(a)
            c[k]+=1;s[k]+=p.area;razones[i]=k
    (destino/'Mallas.json').write_text(json.dumps(m,separators=(',',':'),allow_nan=False))
    escribir(destino/'Registro.json',audit)
    escribir(destino/'Resultado.json',razones)
    print(c)
    print({k:round(s[k])for k in s})
    print('Retenidas para revisión de las 142 candidatas',sorted(con))
if __name__=='__main__':modelos(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),list(map(int,sys.argv[4:])))
