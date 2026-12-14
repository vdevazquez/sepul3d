"""Ajuste local de los cambios de altura. La posición de las rampas no forma parte de la regresión."""
from datos import *
from scipy.special import ndtr
from scipy.optimize import least_squares
from functools import cached_property
def referir(s,e):
    # Estación de la normal al mínimo de la V, dentro de las secciones centrales de trabajo.
    # Este desplazamiento de coordenadas NO cambia la definición de PK en el proyecto.
    s=np.asarray(s);e=np.asarray(e);t=np.clip(s,73.,92.)
    for _ in range(7):
        a=xc(np.minimum(t,FINAL),1);b=xc(np.minimum(t,FINAL),2)
        m=ejeV(t)-e
        t=t-((t-s)+a*m)/np.maximum(.3,1+a*a+b*m)
        t=np.clip(t,73.,92.)
    return t,(e-ejeV(t))*np.sqrt(1+xc(np.minimum(t,FINAL),1)**2)
def valores(t,d):
    a=xc(np.minimum(t,FINAL),1)
    m=d/np.sqrt(1+a*a)
    return t-a*m,ejeV(t)+m
def fijar(t,d):
    s,e=valores(t,d)
    return mundo(s,e)
def normales(q):
    return referir(*recta(q).T)
def eje(s,e,curva):
    return referir(s,e)if curva else (s,e)
def media_m(v):
    a=np.asarray(v)
    if len(a)==0:return dict(n=0)
    return dict(n=len(a),mediana=round(float(np.median(a)),6),mae=round(float(np.mean(np.abs(a))),6),
        rms=round(float(np.mean(a*a)**.5),6),p95_abs=round(float(np.quantile(np.abs(a),.95)),6),max_abs=round(float(np.max(np.abs(a))),6))
def base(t,d,forma):
    u=(np.asarray(t)-PUNTOS[2])*.25
    ad=np.sqrt(d*d+.0004)
    cols=[np.ones_like(u),u,u*u,d]
    if forma=='parabola':
        cols.extend([d*d,u*d])
    if forma in ('V','U','Vab','Uab','Vt'):
        cols.extend([ad])
        if forma in ('U','Uab'):cols.extend([d*d])
        if forma in ('Vab','Uab'):cols.extend([u*d,u*ad])
        if forma=='Vt':cols.extend([u*d])
    return np.column_stack(cols)
class Estimacion:
    def __init__(self,forma='U',curva=True,orientar='sin',sigma=.08,libres=True,indices=(0,1,2,3,4),rob=.024):
        self.forma=forma;self.curva=curva;self.orientar=orientar;self.sigma=sigma;self.libres=libres
        self.indices=list(indices);self.rob=rob;self.k=len(indices);self.u0=PUNTOS[self.indices]
    @cached_property
    def nbase(self):return base(np.array([0.]),np.array([0.]),self.forma).shape[1]
    @cached_property
    def ndir(self):
        return (dict(sin=0,giro=1,curvo=2,evol=3,libre=self.k)[self.orientar]if self.k else 0)
    def matrices(self,t,d):
        B=base(t,d,self.forma)
        h0=(t[:,None]-self.u0)
        if not self.ndir:R=None
        elif self.orientar=='libre':
            R=d[:,None,None]*np.eye(self.k)[None,:,:]
        else:
            R=np.empty((len(t),self.k,self.ndir))
            R[:,:,0]=d[:,None]
            if self.ndir>=2:R[:,:,1]=d[:,None]**2
            if self.ndir>=3:R[:,:,2]=d[:,None]*((self.u0-PUNTOS[2])*.25)
        return B,h0,R
    def desglosar(self,v):
        return (v[:self.nbase],v[self.nbase:self.nbase+self.k],
            (v[self.nbase+self.k:self.nbase+self.k*2]if self.libres else np.zeros(self.k)),
            (v[-self.ndir:]if self.ndir else np.array([])))
    def comp(self,b,h0,R,v,grad=False,brusco=False,anchura=None):
        g,y,x,m=self.desglosar(v)
        h=h0-x
        if len(m):h=h-(R@m)
        sigma=self.sigma if anchura is None else anchura
        q=h/sigma
        C=ndtr(q)if not brusco else (q>=0.).astype(float)
        if grad:
            J=[b,C]
            F=-np.exp(-.5*q*q)*(y/(sigma*np.sqrt(2*np.pi)))
            if self.libres:J.append(F)
            if len(m):J.append(np.einsum('jk,jkl->jl',F,R))
            return np.column_stack(J)
        return b@g+C@y
    def fit(self,s,e,z):
        t,d=eje(s,e,self.curva)
        B,H,R=self.matrices(t,d)
        Q=np.column_stack([B,ndtr(H/max(.14,self.sigma))])
        vm=np.linalg.lstsq(Q,z,rcond=None)[0]
        np0=self.nbase+self.k
        init=np.r_[vm,np.zeros((self.k if self.libres else 0)+self.ndir)]
        if len(init)+2>=len(s):raise ValueError('Escasez de apoyo')
        def residual(v):return self.comp(B,H,R,v)-z
        def derivada(v):return self.comp(B,H,R,v,True)
        if self.libres or self.ndir or self.rob:
            lim=[1.e4]*np0+([.37]*self.k if self.libres else [])+[.32]*self.ndir
            q=least_squares(residual,init,jac=derivada,bounds=(-np.array(lim),np.array(lim)),max_nfev=130,
                x_scale='jac',loss='soft_l1'if self.rob else 'linear',f_scale=self.rob or 1.)
            self.v=q.x;self.N=q.nfev
        else:self.v=init;self.N=1
        self.b,self.altura,self.desp,self.coef=self.desglosar(self.v)
        self.centros=self.u0+self.desp
        self.err=residual(self.v)
        self.medida=media_m(self.err)
        self.rms=self.medida['rms'];self.aic=len(z)*np.log(np.mean(self.err**2))+len(self.v)*2
        self.bic=len(z)*np.log(np.mean(self.err**2))+len(self.v)*np.log(len(z))
        return self
    def salto(self,d):
        d=np.atleast_1d(d);t=np.zeros_like(d)
        _,_,r=self.matrices(t,d)
        return np.tile(self.centros,(len(d),1))+(r@self.coef if self.ndir else 0.)
    def ubicacion(self,d):
        d=np.array(d)
        t=self.salto(d)
        if self.curva:return valores(t,d[:,None])
        return t,np.tile(d[:,None],(1,len(self.centros)))
    def fondo(self,s,e):return base(*eje(s,e,self.curva),self.forma)@self.b
    def estimar(self,s,e,**kw):
        t,d=eje(s,e,self.curva)
        return self.comp(*self.matrices(t,d),self.v,**kw)
    def desnivel(self,s,e):
        t,d=eje(s,e,self.curva)
        return t[:,None]-self.salto(d)
    def volante(self,d):
        g=self.salto(d);z=base(g.ravel(),np.repeat(d,self.k),self.forma)@self.b
        z=z.reshape(g.shape)+np.r_[0.,np.cumsum(self.altura[:-1])]
        return g,z,z+self.altura
    def ficha(self):
        return dict(forma=self.forma,curva=self.curva,orientar=self.orientar,sigma=self.sigma,libres=self.libres,
            indices=self.indices,escala_robusta=self.rob,base=red(self.b,9),altura=red(self.altura,7),centros=red(self.centros),
            angulos=red(self.coef,8),errores=self.medida,bic=round(self.bic,5),aic=round(self.aic,5),nfev=self.N)
    @classmethod
    def importar(cls,m):
        q=cls(m['forma'],m['curva'],m['orientar'],m['sigma'],m['libres'],m['indices'],m['escala_robusta'])
        q.centros=np.array(m['centros']);q.b=np.array(m['base']);q.altura=np.array(m['altura'])
        q.desp=q.centros-q.u0;q.coef=np.array(m['angulos'])
        q.v=np.r_[q.b,q.altura,q.desp if q.libres else [],q.coef]
        return q
class Grupo:
    def __init__(self,v,i):
        self.s=v.s[i];self.e=v.e[i];self.z=v.z[i];self.xy=v.xy[i];self.i=np.flatnonzero(i)
        self.t,self.d=referir(self.s,self.e)
    def fit(self,modelo,sub=None):
        j=slice(None)if sub is None else sub
        return modelo.fit(self.s[j],self.e[j],self.z[j])
    def resid(self,m,j=slice(None),**kw):
        return m.estimar(self.s[j],self.e[j],**kw)-self.z[j]
def consulta(serie,ancho=None,l=77.5,r=88.25,modo='simple'):
    p=serie
    i=(p.s>=l)&(p.s<=r)&(p.c==2)
    if modo=='simple':i&=p.sencillo
    if modo=='multiple':i&=~p.sencillo
    if ancho is None:i&=(p.e>=.1)&(p.e<=2.2)
    else:
        t,d=referir(p.s[i],p.e[i]);j=np.flatnonzero(i);A,B=(-ancho,ancho) if type(ancho)!=tuple else ancho
        i[j]&=(d>=A)&(d<=B)
    return Grupo(serie,i)
def subdiv(g,por):
    if por=='X':return np.floor(g.xy[:,0]*2)
    if por=='Y':return np.floor(g.xy[:,1]*2)
    if por=='T':return np.floor((g.s-77.5)*2)
    if por=='D':return np.floor((g.e-.1)/.42)
    if por=='1m':return np.floor((g.s-77.5))
    if por=='2d':return np.floor(2*g.s)*21+np.floor(g.e/.4)
    if por=='uno':return np.arange(len(g.s))
    if por=='filas':
        # Pliegues alternos por paridad de la cuadrícula, sensibles a la densidad de observación.
        return (np.floor(g.xy[:,0]*2)+np.floor(g.xy[:,1]*2))%3
    raise ValueError(por)
def validar(g,opciones,por,extra=False):
    sub=subdiv(g,por)
    err=np.zeros_like(g.s);errb=err.copy();ps=[]
    for k in np.unique(sub):
        i=sub!=k;d=~i
        q=g.fit(Estimacion(**opciones),i)
        err[d]=g.resid(q,d);errb[d]=g.resid(q,d,brusco=True)
        ps.append(np.r_[q.centros,q.altura,q.coef])
    a,b=media_m(err),media_m(errb)
    return dict(continuo=a,vertical=b,coef=red(ps)if extra else None)
def lista_modelos():
    out={'plano':dict(forma='parabola',curva=False,orientar='sin',indices=()),'parabola':dict(forma='parabola',curva=False),
         'U_sin':dict(forma='U',indices=()),'V_sin':dict(forma='V',indices=()),'V_giro':dict(forma='V',orientar='giro'),
         'U_giro':dict(forma='U',orientar='giro'),'U_curvo':dict(forma='U',orientar='curvo'),'U_evol':dict(forma='U',orientar='evol'),
         'U_libre':dict(forma='U',orientar='libre'),'Uab':dict(forma='Uab',orientar='giro'),
         'V':dict(forma='V'),'U':dict(forma='U'),'U_abierta':dict(forma='U',rob=0.)}
    for s in [.02,.04,.06,.11,.14,.18,.23]:out['U_'+str(s)]=dict(forma='U',sigma=s)
    return out
def diagnostico():
    v=nuevo()
    g=consulta(v);assert len(g.s)==112
    np.testing.assert_array_equal(g.i,leer(PL/'Tramo_alto.json')['indices_cero_en_Suelo'])
    print('dV',cuant(g.d),'e-v',cuant(g.e-g.d))
    z={}
    for k,opt in lista_modelos().items():
        q=g.fit(Estimacion(**opt))
        cv={u:validar(g,opt,u) for u in ['T','D','1m']}
        valores=[(round(100*t['continuo']['rms'],2),round(100*t['vertical']['rms'],2))for t in cv.values()]
        z[k]=q.ficha()|dict(validacion=cv,vertical=media_m(g.resid(q,brusco=True)))
        print(k,round(100*q.rms,3),round(q.bic,2),'   '.join(str(x)for x in valores), q.centros.round(2),np.round(100*q.altura,1),q.coef.round(3))
    salvar('Modelos.json',dict(experimento='Ajuste en los 112 retornos simples. Los cinco centros proceden de la detección anterior. BIC condicional, con escala fija. Validación de ajuste en las zonas ya conocidas.',estudios=z))
def extensiones():
    a=antiguo();v=nuevo()
    for p in [v,a]:
        for w in [None,.92,1.05,1.16,1.23,1.31,1.42,1.56,1.72,1.85,2.]:
            g=consulta(p,w)
            if len(g.z)<23:continue
            f=g.fit(Estimacion())
            print(p.nombre[:6],w,len(g.z),np.round([f.rms,np.median(np.abs(f.err))],3),f.centros.round(2),np.round(100*f.altura,1),f.b.round(3))
if __name__=='__main__':
    diagnostico()
    if os.getenv('EXTENSIONES'):extensiones()
