"""Volúmenes sobresalientes medidos. Evitar clasificar su uso o tipo.
Se emplean la agrupación de retornos elevados y la huella convexa de apoyo.
No se aceptan cuerpos nuevos sin evidencia en al menos otra pasada o campaña.
"""
from concordancia import *
from shapely import MultiPoint,contains_xy
from scipy.sparse.csgraph import connected_components
def agrupaciones(p,q,d):
    dif=q[:,2]-evaluar_recortes(matriz(q),d)
    t=q[(dif>.445)&(dif<3.19)]
    if not len(t):return
    t=t[distance(points(t[:,:2]),p.boundary)>.38]
    if len(t)<6:return
    posiciones=t[:,:3].copy();posiciones[:,2]*=.74
    arbol=cKDTree(posiciones)
    M=arbol.sparse_distance_matrix(arbol,.89,output_type='coo_matrix')
    n,g=connected_components(M,directed=False)
    for j in range(n):
        X=t[g==j]
        if len(X)>=6 and len(X)/len(q)<.15:yield X
def comprobar_parcela(p,d,q,previa):
    an=[]
    for grupo in agrupaciones(p,q,d):
        casco=MultiPoint(grupo[:,:2]).convex_hull
        if not isinstance(casco,Polygon) or casco.area<.25 or casco.area>12:continue
        if casco.area/len(grupo)>.33 or casco.minimum_rotated_rectangle.area>casco.area*1.95:continue
        if np.max(np.ptp(grupo[:,:2],axis=0))>6.0:continue
        norma=casco.buffer(.069,join_style='mitre',mitre_limit=1.6).simplify(.045,preserve_topology=True)
        if not p.contains(norma)or norma.distance(p.boundary)<.23:continue
        if any(Polygon(t['anillo']).distance(norma)<.23 for t in an):continue
        # Reducir a horizontal sólo con plataforma observada muy plana.
        X=matriz(grupo)
        g=np.linalg.lstsq(X,grupo[:,2],rcond=None)[0]
        if np.std(grupo[:,2])<.051 and np.linalg.norm(g[:2])<.079:g=np.array([0.,0.,np.median(grupo[:,2])])
        if np.linalg.norm(g[:2])>.63 or np.percentile(abs(X@g-grupo[:,2]),90)>.125:continue
        borde=np.rint(np.asarray(norma.exterior.coords)[:-1]*PREC)/PREC
        zg=matriz(borde)
        base=evaluar_recortes(zg,d)
        if min(zg@g-base)<.26 or max(zg@g-base)>3.25:continue
        dentro=contains_xy(norma,q[:,0],q[:,1])
        solapa=matriz(q[dentro])@g-q[dentro,2]
        if np.mean(abs(solapa)<.215)<.78:continue
        # Fuera de la directriz de ajuste. Si solo existe una pasada útil,
        # exigir una observación compatible del vuelo anterior en el polígono.
        antiguo=previa[contains_xy(norma,previa[:,0],previa[:,1])]
        coinciden=np.sum(abs(matriz(antiguo)@g-antiguo[:,2])<.31)if len(antiguo)else 0
        if len(np.unique(grupo[:,6]))<2 and coinciden<1:continue
        an.append(dict(anillo=borde.tolist(),plano=g.round(8).tolist(),n=len(grupo),anterior=int(coinciden)))
    return an
def ejecutar(origen,destino,relieve):
    gr=np.load(relieve/'Cotas.npy')*.01
    D=leer(origen/'D/Resultado.json')
    C=leer(origen/'C/Cuerpos.json')
    B=leer(origen/'B/Planos.json')
    m=[];audit=[];razones={};c=Counter();s=Counter()
    destino.mkdir(exist_ok=True,parents=True)
    con=[]
    with np.load(origen/'Nuevas.npz')as nube,np.load(origen/'Anteriores.npz')as his:
        for i in regiones()[0]:
            p=huella(i)
            f=nube[str(i)];a,b,_=separacion(i,f)
            d=C.get(str(i),B.get(str(i)))
            if d is None:continue
            if str(i) not in C:d={k:d[k]for k in('planos','grupos','forma')}
            anexos=comprobar_parcela(p,d,f[a],his[str(i)])
            if not anexos:continue
            try:
                datos=dict(d,anexos=anexos)
                cub,info=evaluar_control(i,p,datos,f,gr,fuente='2025 con volúmenes superiores cotejados')
                m.append(cub);audit.append(info)
                k='ajustada';con.append((i,D[str(i)],len(anexos)))
            except Aplazar as a1:k=str(a1)
            c[k]+=1;s[k]+=p.area;razones[i]=k
    (destino/'Mallas.json').write_text(json.dumps(m,separators=(',',':'),allow_nan=False))
    escribir(destino/'Registro.json',audit)
    escribir(destino/'Resultado.json',razones)
    print(c)
    print({k:round(s[k])for k in s})
    print('Con anexo',con)
if __name__=='__main__':ejecutar(*map(Path,sys.argv[1:4]))
