"""Contrasta la distancia normal mínima a las superficies de prueba.
Un punto que alcanza directamente una tabica puede no coincidir con el piso
superior o inferior sobre su XY. Se conservan ambas medidas, sin excluir casos."""
from malla import *
def proyectar(q,m):
    a,b,c=[m.v[f] for f in m.f.T]
    u=b-a;v=c-a
    n=np.cross(u,v);n/=np.linalg.norm(n,axis=1)[:,None]
    r=q-a
    h=(r*n).sum(axis=1)
    # Borde interior por signos sobre la normal. Alternativa exacta sobre cada lado.
    dentro=np.ones(len(a),bool);d=np.full(len(a),np.inf)
    for x,u in [(a,b-a),(b,c-b),(c,a-c)]:
        w=q-x
        dentro&=(np.cross(u,w)*n).sum(axis=1)>=-1.e-14
        t=np.clip((w*u).sum(axis=1)/(u*u).sum(axis=1),0.,1.)
        d=np.minimum(d,np.linalg.norm(w-u*t[:,None],axis=1))
    d[dentro]=np.abs(h[dentro])
    k=int(np.argmin(d))
    return d[k],k,bool(m.vert[k])
def calcular(v,orig,nueva,sel):
    xy=v.xy[sel]
    z=v.z[sel]
    control=orig.z(xy);ensayo=nueva.z(xy)
    dentro=np.isfinite(control)
    assert np.array_equal(dentro,np.isfinite(ensayo))
    ij=np.flatnonzero(sel)[dentro]
    a=[];b=[];c=[]
    for p in np.c_[xy[dentro],z[dentro]]:
        a.append(proyectar(p,orig)[0])
        d,j,frente=proyectar(p,nueva)
        b.append(d);c.append(frente)
    a=np.array(a);b=np.array(b)
    m,n=control[dentro]-z[dentro],ensayo[dentro]-z[dentro]
    h=Estimacion.importar(leer(D/'Respaldo.json')['estimacion']).desnivel(v.s[ij],v.e[ij])
    cercano=abs(h).min(axis=1)
    def medidas(k):
        datos=dict(n=int(k.sum()),normal_antes=media_m(a[k]),normal_prueba=media_m(b[k]),altura_antes=media_m(m[k]),
            altura_prueba=media_m(n[k]),mas_cerca_de_tabica=int(np.sum(k&np.array(c))),
            mejoran_1mm=int(sum(b[k]<a[k]-.001)),empeoran_1mm=int(sum(b[k]>a[k]+.001)))
        return datos
    r=dict(cobertura=medidas(cercano>=0),cerca=medidas(cercano<.09),exterior=medidas(cercano>=.09),
       por_cambio=[medidas(np.abs(x)<.53)for x in h.T],por_retirar=[dict(radio=u,lectura=medidas(cercano>=u))for u in [.025,.05,.10,.15]])
    return r
def observar():
    v=nuevo();m0=Malla(P2);m=Malla(leer(D/'Visible.json'))
    x=calcular(v,m0,m,v.ventana(76.25,89.5,-3.5,3.5))
    r=dict(sha256=sha(D/'Visible.json'),metodo='Distancia euclídea al plano de la cara si la proyección queda dentro y al pie de cada segmento si queda fuera. Se comprueban las superficies completas contra los retornos con XY sobre el recorte. También se guarda el error Z de la intersección vertical previo y posterior. Los ecos a menos de 9 cm en progresiva de un canto se registran por separado sin retirarlos del total.',**x)
    for k in ['cobertura','cerca','exterior']:
        o=r[k]
        print(k,o['n'],o['mas_cerca_de_tabica'],[o[c]['rms']for c in ['altura_antes','altura_prueba','normal_antes','normal_prueba']])
    salvar('Distancias.json',r)
if __name__=='__main__':observar()
