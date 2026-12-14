"""Distancias de puntos reales al firme visible, sin filtrar por el error observado."""
from rampa import *
def localizador(d):
    v=np.asarray(d['vertices'],dtype=np.float32).astype(float)
    tr=np.asarray(d['triangulos'])
    w=v[tr[:,:3]];z=w[:,:,2]
    import shapely as sh
    F=sh.polygons(w[:,:,:2])
    elev=np.linalg.solve(np.concatenate((w[:,:,:2],np.ones((*w.shape[:2],1))),2),z[:,:,None]).squeeze(-1)
    red=sh.STRtree(F)
    def f(X,dominio=True):
        u,v=red.query(sh.points(X),predicate='intersects')
        h=np.full(len(X),np.nan)
        h[u]=np.sum(np.c_[X[u],np.ones(len(u))]*elev[v],1)
        if dominio:assert np.isfinite(h).all(),X[~np.isfinite(h)][:5]
        return h
    return f
def comparar(p,ano,f):
    x,y,z,t=p[:,:4].T
    ac=(x>-5.89)&(x<65.25)
    if ano==2025:ac&=p[:,4].astype(np.uint32)%5==1
    # Las dos clasificaciones no son equivalentes. En la segunda cobertura 11 incluye viario.
    cl=ac&((t==2) if ano==2025 else np.isin(t,[2,11]))
    P=xy(p)
    pre=altura(P);post=f(P,False)
    post=np.where(np.isfinite(post),post,pre)
    bajos=cl&(y>borde2(x)+.26)&(y<-11.15)
    cal=cl&(y>borde(x)+.4)&(y<pas(x)-.19)
    rampa=cl&(x>2.)&(y>pas(x)+.26)&(y<borde2(x)-.285)
    via=cl&(y>-24.)&(y<borde(x)-.42)
    plaza=cl&(y>.67)&(y<5.68)
    alero=cl&(y>cantil(x)+.3)&(y<12.97)&(x<60.6)
    m=np.isin(t,[2,11])&(x>86.75)&(x<103.74)&(y>.38)&(y<3.12)
    if ano==2025:m&=p[:,4].astype(np.uint32)%5==1
    juntos=via|cal|rampa|bajos|plaza|alero
    informe={}
    for k,i in [('conjunto',juntos),('calzada',via),('acera',cal),('rampa',rampa),('vía baja',bajos),('plaza',plaza),('pie norte',alero),('Vado',m)]:
        assert np.isfinite(post[i]).all()
        def leer_error(zp):
            dif=abs(zp-z)
            if not i.any():return {'n':0}
            return dict(**stats(dif[i]),mayores_50cm=int(sum(dif[i]>.5)),peor_uvz=p[i,:3][np.argmax(dif[i])].round(4).tolist())
        informe[k]=dict(anterior=leer_error(pre),actual=leer_error(post))
    return informe
def medir(d,carpeta):
    f=localizador(leer(carpeta/'Calzada.json'))
    resultado={}
    for n,id in [(2025,'eco3'),(2018,'eco18')]:
        t=np.load(d/(id+'.npy'))
        q=comparar(t,n,f)
        resultado[str(n)]=q
        for k,r in q.items():print(n,k,r['actual']['n'],r['anterior'].get('p95'),r['actual'].get('p95'),r['actual'].get('maximo'),r['actual'].get('mayores_50cm'))
    escribir(carpeta/'Altimetria.json',resultado)
if __name__=='__main__':medir(Path(sys.argv[1]),Path(sys.argv[2])if len(sys.argv)>2 else aqui)
