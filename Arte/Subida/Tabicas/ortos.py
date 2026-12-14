"""Contraste georreferenciado del brillo de los cinco mosaicos PNOA.
Se conservan los centros de píxel. En la variante que ajusta un desplazamiento por
mosaico, la posición evaluada se retira por completo del cálculo de ese desplazamiento."""
from modelo import *
CENTRAL=(-1.1,1.1)
HUECO=.18
FLANCO=(.34,.72)
class Muestra:
    def __init__(self,p,m):
        i=p.ventana(76.15,88.93,-3.1,3.1)
        self.s=p.s[i];self.e=p.e[i];self.l=p.luz[i]
        self.t,self.d=referir(self.s,self.e)
        self.h=m.desnivel(self.s,self.e)
        self.q=np.argmin(abs(self.h),axis=1);self.seg=np.min(abs(self.h),axis=1)
        self.k=self.h[np.arange(len(self.q)),self.q]
        self.partes=[np.flatnonzero(self.q==i)for i in range(self.h.shape[1])]
    def perfil(self,n,a,b,corr=0.,w=HUECO,flanco=FLANCO):
        j=self.partes[n]
        h=self.k[j]-corr;d=self.d[j];l=self.l[j]
        g=(d>=a)&(d<b);f=np.abs(h)
        centro= g&(f<=w);flancos=g&(f>=flanco[0])&(f<=flanco[1])
        x=centro|flancos
        n0=int(centro.sum());n1=int(flancos.sum())
        if n0<2 or n1<3 or x.sum()<5:return None
        h0=h[x];d0=d[x];c0=centro[x].astype(float)
        y=l[x]
        A=np.column_stack([np.ones_like(h0),h0,d0,c0])
        # Restar tendencias lineales de iluminación. No hay remuestreo.
        coeff=np.linalg.lstsq(A,y,rcond=None)[0]
        return np.array([n0,n1,coeff[-1],np.mean(l[centro])-np.mean(l[flancos]),np.median(l[centro])-np.median(l[flancos])])
    def alineacion(self,n,desfase):
        i=self.partes[n]
        g=(self.d[i]>=CENTRAL[0])&(self.d[i]<=CENTRAL[1])&(self.seg[i]<=.90)
        i=i[g]
        h=self.k[i];d=self.d[i];y=self.l[i]
        B=np.column_stack([np.ones_like(h),h,d,h*d,d*d])
        r=y-B@np.linalg.lstsq(B,y,rcond=None)[0]
        curvas=np.exp(-.5*((h[:,None]-desfase)/.145)**2)
        curvas-= B@np.linalg.lstsq(B,curvas,rcond=None)[0]
        return (curvas.T@r)/np.maximum(1.e-6,np.linalg.norm(curvas,axis=0)*np.linalg.norm(r))
    def registro(self):
        ds=np.linspace(-.28,.28,29)
        k=np.vstack([self.alineacion(n,ds)for n in range(5)])
        # Sin conocer el salto que se quiere predecir, la compensación queda acotada por el tamaño del píxel.
        out=[]
        for n in range(5):
            y=np.mean(np.delete(k,n,axis=0),axis=0)
            best=ds[np.argmax(y)]if np.max(y)>0 else 0.
            out.append(float(best))
        return np.array(out),k
def datos(M,tramo=CENTRAL,desfases=None,**kw):
    a,b=tramo
    X=np.full((len(M),5,5),np.nan)
    for j,(y,v)in enumerate(M.items()):
        for n in range(5):
            q=v.perfil(n,a,b,desfases[j,n]if desfases is not None else 0.,**kw)
            if q is not None:X[j,n]=q
    return X
def serie(x):
    x=np.ravel(x)
    v=x[np.isfinite(x)]
    if not len(v):return dict(n=0)
    return dict(n=len(v),positivos=int(sum(v>0)),promedio=round(float(np.mean(v)),4),mediana=round(float(np.median(v)),4),intervalo=cuant(v))
def lista(a):return np.where(np.isfinite(a),np.round(a,4),None).tolist()
def condensar(X):
    p=X[:,:,2]
    return dict(contraste=lista(p),bruto=lista(X[:,:,3]),n_centro=lista(X[:,:,0]),
      por_cambio=[serie(v)for v in p.T],por_vuelo=[serie(v)for v in p],total=serie(p),sin_corregir=serie(X[:,:,3]))
def barrer(M,tramos):
    ds=np.array([g.registro()[0]for g in M.values()])
    salida=[]
    for a,b in tramos:
        X=datos(M,(a,b))
        U=datos(M,(a,b),ds)
        salida.append(dict(limites=red([a,b]),base=condensar(X),compensado=condensar(U)))
    return salida
def radios(M):
    # Cada prueba emplea la misma selección de cambios, sin buscar la mejor cota.
    ds=np.arange(-2.20,2.201,.10)
    valores=np.array([datos(M,(d-.34,d+.34))[:,:,2]for d in ds])
    def medicion(v):
        medias=np.array([np.nanmean(w)if np.isfinite(w).sum()>=8 else np.nan for w in v])
        base=medias[(np.abs(ds)<.92)&np.isfinite(medias)]
        if not len(base):return [None,None]
        ref=.5*np.median(base)
        lados=[]
        for signo in [-1,1]:
            k=np.where(ds*signo>=.78)[0][::signo]
            ok=[q for q in k if np.isfinite(medias[q])and medias[q]<ref]
            lados.append(round(float(ds[ok[0]]),3)if len(ok)else None)
        return lados
    om=[medicion(np.delete(valores,j,axis=1))for j in range(5)]
    pk=[medicion(np.delete(valores,j,axis=2))for j in range(5)]
    return dict(criterio='Primera ventana transversal de 68 cm con media de contraste bajo la mitad de la referencia central. Se compara desde |d| 0,78 m. Indicio de color, no linde ni final de la cara.',
      franjas=[dict(d=round(float(t),3),muestra=serie(z))for t,z in zip(ds,valores)],globales=medicion(valores),retiro_vuelo=om,retiro_posicion=pk)
def diagnostico(M):
    ds=np.array([g.registro()[0]for g in M.values()])
    k=np.array([g.registro()[1]for g in M.values()])
    reg=datos(M);aux=datos(M,desfases=ds)
    corr=np.arange(-.5,.501,.05)
    # Grado de especificidad de la mediana respecto a bandas adelantadas y retrasadas.
    vals=np.array([datos(M,desfases=np.full((len(M),5),d))[:,:,2]for d in corr])
    m=radios(M)
    grupos=[(-2.2,-1.45),(-1.45,-.8),(-.8,0.),(0.,.8),(.8,1.45),(1.45,2.2)]
    w=barrer(M,grupos)
    print('contraste en centro, filas = años',reg[:,:,2].round(1))
    print('centro compensado',aux[:,:,2].round(1),'compensación calculada con las otras posiciones',ds.round(2))
    for r in w:
        print(r['limites'],'n y positivos',[(i['n'],i.get('positivos'),i.get('mediana'))for i in r['base']['por_cambio']],r['base']['total'])
    print('ancho de respuesta',m['globales'],m['retiro_vuelo'],m['retiro_posicion'])
    print('corrimientos',[(round(d,2),round(np.nanmedian(v),1),np.sum(v>0))for d,v in zip(corr,vals)])
    return dict(años=list(M),peso='Regresión de claridad sobre constante, desplazamiento del cambio, distancia lateral y pertenencia a banda central ±0,18 m. Flancos 0,34 a 0,72 m. Desplazamiento opcional con máximo de correlación a un núcleo gaussiano de 0,145 m sobre los otros cuatro cambios del mismo vuelo.',
        central=condensar(reg),compensacion=red(ds),compensado=condensar(aux),coeficientes_correlacion=red(k,4),
        especificidad=[dict(corrimiento=round(float(d),3),indice=serie(v))for d,v in zip(corr,vals)],franjas=w,
        lectura_de_color=m)
if __name__=='__main__':
    g=consulta(nuevo());q=g.fit(Estimacion(**json.loads(os.getenv('CONFIG','{}'))))
    M={y:Muestra(p,q)for y,p in ortos().items()}
    r=diagnostico(M)
    salvar('Ortogonal.json',dict(estimacion=q.ficha(),cobertura=B['ortos'],credito=B['credito_orto'],metodo=r))
