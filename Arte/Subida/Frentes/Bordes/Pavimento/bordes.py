"""Contraste de hipótesis del fondo y de dos posibles transiciones de cota.
Las posiciones de las líneas de cambio se ensayan sin imponer un ancho total.
"""
from canal import *
class Franjas(Canal):
    def cuadratica(self,sin=None):
        k=np.ones(len(self.s),bool)if sin is None else ~sin
        A=np.column_stack([self.X,self.C*self.e[:,None],self.e**2])
        p=minimo(A[k],self.z[k]);e=-(self.m@p[self.i:self.j])/(2*p[-1])
        return e,self.z-A@p
    def radial(self,p,r=.2,sin=None,bordes=False):
        k=np.ones(len(self.s),bool)if sin is None else ~sin
        i,j=self.i,self.j
        var=6 if bordes else 2
        ini=p[:j+2];t0=self.segmento[-1]
        inf=np.r_[np.full(i,-1.e4),np.full(j-i,t0-1.10),.026,-.056]
        sup=np.r_[np.full(i,1.e4),np.full(j-i,t0+1.10),.28,.056]
        prueba=[[]]
        if bordes:
            prueba=[[.06,.06,1.30,1.30],[.05,.05,.95,1.60],[.05,.05,1.61,1.13],[.05,.05,1.75,1.75]]
            if len(p)==j+6:prueba=[list(p[-4:]),*prueba]
            inf=np.r_[inf,.0,.0,.80,.80]
            sup=np.r_[sup,.20,.20,2.10,2.10]
        def calculo(t,jac=False):
            x=self.e-self.C@t[i:j]
            a=np.sqrt(x*x+r*r)
            residual=self.X@t[:i]+t[j]*a+t[j+1]*x-self.z
            df=t[j]*x/a+t[j+1];m=[]
            if bordes:
                ix,iy,dx,dy=t[-4:]
                # Cada lado se ajusta por separado. Ambos pasos se dejan llegar a cero.
                sd=expit((-x-dx)/.05);si=expit((x-dy)/.05)
                gd=ix*sd*(1.-sd)/.05;gi=iy*si*(1.-si)/.05
                df+=gi-gd;residual+=ix*sd+iy*si
                m=[sd,si,-gd,-gi]
            if jac:return np.column_stack((self.X,-df[:,None]*self.C,a,x,*m))
            return residual
        mejores=[]
        for x in prueba:
            p0=np.clip(np.r_[ini,x],inf+1.e-6,sup-1.e-6)
            sol=least_squares(lambda y:calculo(y)[k],p0,loss='soft_l1',jac=lambda y:calculo(y,True)[k],bounds=(inf,sup),f_scale=.025,max_nfev=155,xtol=1.e-9)
            mejores.append(sol)
        sol=min(mejores,key=lambda h:h.cost)
        return sol.x,self.curva(sol.x),-calculo(sol.x)
    def lectura(self):
        p=self.ajustar()
        centro=self.curva(p)
        d=self.delta(p)
        apartados={}
        for rad in [.12,.28,.52,.86]:
            pr,ce,err=self.radial(p,rad)
            apartados[str(rad)]=dict(delta_m=qs(ce-centro),ajuste=errors(err),centro=ce.round(4))
        z,rez=self.cuadratica()
        mb,t,eb=self.radial(p,.25,bordes=True)
        quitar=[]
        l,r=self.segmento[:2]
        for x in np.arange(l,r):quitar.append(('metro',x,(self.s>=x)&(self.s<x+1)))
        for x in np.arange(-2.4,2.4,.4):quitar.append(('banda',round(x,2),(d>=x)&(d<x+.4)))
        for x,y,id in [(-.38,.38,'centro'),(-4,-.8,'derecho'),(.8,4,'izquierdo')]:quitar.append((id,x,(d>=x)&(d<y)))
        lista=[];var=[];omit=[];pred=[];quad=[]
        for tipo,x,k in quitar:
            if k.sum()==0:continue
            pp=self.ajustar(k,p)
            a,et,er=self.radial(pp,.25,k,True)
            c,eq=self.cuadratica(k)
            if tipo=='metro':pred.extend(er[k]);quad.extend(eq[k])
            lista.append(dict(retira=tipo,desde=round(float(x),3),n_fuera=int(k.sum()),saltos_ajuste_cm=(a[-4:-2]*100).round(2),
              radios_m=a[-2:].round(4),ancho_m=round(float(a[-2:].sum()),4),variacion_v_m=qs(abs(self.curva(pp)-centro)),
              variacion_cuadratica_m=qs(abs(c-z)),variacion_cambios_m=qs(abs(et-t))))
            if tipo in ['metro','banda','centro']:
                var.extend([self.curva(pp),et,c])
                omit.append(a[-4:])
        todos=np.vstack([centro,z,t,*[v['centro']for v in apartados.values()],*var])
        indica=np.quantile(todos,[0,.05,.50,.95,1],axis=0)
        comparacion=[]
        for tipo in ['metro','banda']:
            ctrl=[p for p in lista if p['retira']==tipo]
            med=np.array([np.r_[p['saltos_ajuste_cm'],p['radios_m'],p['ancho_m']]for p in ctrl])
            comparacion.append(dict(tipo=tipo,n=len(ctrl),minimos=np.min(med,axis=0),maximos=np.max(med,axis=0),cuantiles_05_95=np.quantile(med,[.05,.95],axis=0).round(4)))
        return dict(n=len(self.e),cuadratica=dict(ajuste=errors(rez),centro=z.round(4),reserva=errors(np.array(quad)),diferencias_con_v_m=qs(z-centro)),radios=apartados,
             banda=dict(ajuste=errors(eb),reserva=errors(np.array(pred)),delta_centro_m=qs(t-centro),centro=t.round(4),desnivel_derecho_izquierdo_cm=(mb[-4:-2]*100).round(3),
                         radios_m=mb[-2:].round(5),anchura_m=round(float(mb[-2:].sum()),5),pendiente_derecha_izquierda_pct=((mb[self.j]+np.array([-1,1])*mb[self.j+1])*100).round(3)),
             resumen_omisiones=comparacion,pruebas=lista,
             lectura_centro=dict(muestras=todos.shape[0],extension_p05_p95_m=qs(indica[3]-indica[1]),campos=['s','e_min','e_p05','e_mediana','e_p95','e_max'],
                                puntos=np.column_stack((self.seg,indica.T)).round(5)))
def generar(w):
    datos=Datos(w);resultados={}
    for n,r in TRAMOS.items():
        d=Franjas(datos,r);b=d.lectura();resultados[n]=b
        print(n,b['n'],'diferencia cuadrática',b['cuadratica']['diferencias_con_v_m'])
        print('banda',{k:v for k,v in b['banda'].items()if k!='centro'})
        print('omisiones',b['resumen_omisiones'],'ancho incertidumbre centro',b['lectura_centro']['extension_p05_p95_m'])
    return dict(metodo='La cota longitudinal y el centro se interpolan por cúbicas naturales. En la variante de cambios se añaden dos transiciones logísticas de escala 5 cm y altura no negativa, entre 0,8 y 2,1 m del centro de la sección. Los intervalos se refieren a los ajustes, sin equivaler a certeza material de los límites.',
          campos_omisiones=['desnivel_derecho_cm','desnivel_izquierdo_cm','radio_derecho_m','radio_izquierdo_m','ancho_m'],series=resultados)
if __name__=='__main__':
    d=generar(Nube(sys.argv[1]))
    if '--guardar'in sys.argv:guardar('Bandas.json',d)
