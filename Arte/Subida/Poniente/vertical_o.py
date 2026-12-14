"""Escala lateral de las marcas y distancia entre planos, sin fijar espesor del hierro."""
from anclaje_control import *
def stats(P):
    return np.quantile(P,[0,.5,1],axis=0).round(6).tolist()
def project(n,x,v='comun'):
    c=getcam(n,v);u=np.array(x)
    r=c.rayos(np.c_[u,u*0+Y[n]])
    t=r[:,0]/r[:,1]
    return c.o[0]-c.o[1]*t,t
def par(x17,x19,v='comun'):
    a,b=project(17,x17,v);x,y=project(19,x19,v)
    e=(x-a)/(b-y);return np.c_[a+b*e,e]
def ensayo(q):
    repro={}
    for v,a in A.items():
        s0,e0,z0=a['centro'];w=a['ancho']
        rows={}
        for i in range(4):
            r=dict()
            s,d=cruce(v,i);m=np.median(d)
            dt=m-e0
            r.update(offset_jamba=float(dt),mediana_abs=float(m),std=float(np.std(d)),s=s.round(5).tolist(),e=d.round(5).tolist())
            def pegado(n):
                mediana=np.array([barra(n,q,j,v,dt)for j in range(4)])
                return mediana
            r['alturas']={n:pegado(n).round(5).tolist()for n in (17,19)}
            X,Y=lineas(19,v)
            r['franjas_s']=(X+Y*m).round(5).tolist()
            r['franjas_entre_jambas']=((X+Y*m-(s0-.5*w))/w).round(5).tolist()
            marcoN=par([198.25],[441.75],v)[0]
            r['marco_N']=[float(marcoN[0]-(s0-.5*w)),float(marcoN[1]-m)]
            centro=par([214],[479.375],v)[0]
            r['centro']=[float(centro[0]-s0),float(centro[1]-m)]
            preds=ordx(getcam(17,v),X+Y*m,m,470.)
            r['primeras_x17']=preds[:4].round(4).tolist()
            r['interrupcion_17']=float(preds[6])
            rows[i]=r
        repro[v]=rows
    salida={}
    for n in range(4):
        rr=[d[n]for d in repro.values()]
        p={k:stats(np.array([r[k]for r in rr]))for k in ('offset_jamba','mediana_abs','std','marco_N','centro','interrupcion_17')}
        p['altura']=stats([np.mean(list(r['alturas'].values()),axis=0)for r in rr])
        p['promedio_anchos']=stats([np.diff(r['franjas_s']).mean()for r in rr])
        salida[n]=p
    return dict(pruebas=repro,resumen=salida)
if __name__=='__main__':
    q=serie_vertical();r=ensayo(q)
    Path('vertical_o.json').write_text(json.dumps(r,indent=1,ensure_ascii=False))
    for i,v in r['resumen'].items():print(i,v)
