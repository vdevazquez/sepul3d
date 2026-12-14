from bandas_h import *
from fase import ordx
from hbands import analizar
def arco(n,d):
    x,y,b,z=analizar(n,d)
    if n==19:
        mask=(x>464)&(x<507)
        upper=(y>521)&(y<546)
        lower=(y>552)&(y<590)
        ref=((y>557)&(y<581))
    else:
        mask=(x>206)&(x<215.5)
        upper=(y>419)&(y<431)
        lower=(y>439)&(y<463)
        ref=((y>439)&(y<448))
    m=z[:,mask]
    model=np.median(m[ref],axis=0)
    h=m@model/(model@model)
    def resumen(v):
        return dict(n=int(v.sum()),filas=np.round(np.quantile(h[v],[.05,.5,.95]),4).tolist(),mad=float(np.median(np.std(m[v],axis=1))))
    return dict(sobre_travesano=resumen(upper),bajo_travesano=resumen(lower),muestra_ref=np.round(x[mask][::10],2).tolist())
def corte(q,n,c,s,e):
    gx=q[:,0]-ANCHOR[n];m=np.polyfit(gx,q[:,1],1)
    Y=m[1]
    for k in range(4):
        X=ordx(c,np.array([s]),e,Y)[0]
        Y=m[1]+m[0]*(X-ANCHOR[n])
    return c.plano(np.array([X,Y]),1,e)
def barra(n,Q,j,ajuste,de,base='sombra_base'):
    v=A[ajuste];s,e,z=v['centro']
    c=getcam(n,ajuste)
    a=corte(Q[n][j],n,c,s,e+de)
    t=corte(np.array(BANDAS_O[base][n]),n,c,s,e+de)
    return a[2]-t[2]
def registro():
    F={n:foto(n)for n in [17,19]}
    Q={n:[curva(n,d,j)for j in range(4)]for n,d in F.items()}
    registros={}
    for n in Q:
        R={}
        for j in range(4):
            central=barra(n,Q,j,'comun',-.18)
            conjunto=np.array([[barra(n,Q,j,a,b) for b in np.r_[.0,-.08,-.18,-.30,-.45]] for a in A])
            R[j]=dict(referencia=round(float(central),5),envolvente=np.quantile(conjunto,[0,.5,1]).round(5).tolist(),intervalo_comun=np.round(conjunto[1],5).tolist())
        registros[n]=dict(h=R,contraste=arco(n,F[n]))
    ruta=Path('escalas.json');ruta.write_text(json.dumps(registros,indent=1))
    return Q,F,registros
if __name__=='__main__':
 q,d,r=registro()
 for n in [17,19]:
    print(n,r[n])
