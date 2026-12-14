"""Ensayo visible, sin escribir a la malla activa, el catálogo ni el código del juego.
Este programa inserta las tabicas dentro de la copia de Perfil_2. Para las posiciones de
los pies se comprueba también Perfil_2 intacto, que tiene una única altura por XY."""
from modelo import *
from collections import Counter,defaultdict
import shapely as sg
from scipy.spatial import cKDTree
P2=leer(PL/'Perfil_2.json')
assert sha(PL/'Perfil_2.json')=='567e74d713e916ee645775e0206f2b08818eaf2b73ae28ecc2cf3a914f381d1a'
def cross2(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def suave(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def calcular_base(q):
    return np.asarray(q['vertices']),np.asarray(q['triangulos'])[:,:3]
def aristas(f):
    return [(int(a),int(b))for p in f for a,b in zip(p,np.roll(p,-1))]
class Malla:
    def __init__(self,q,fp=True):
        v,f=calcular_base(q)
        self.v=v.astype('f4').astype(float)if fp else v.astype(float);self.f=f
        p=self.v[f]
        self.normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        self.vert=np.abs(self.normal[:,2])<1.e-12
        p=p[~self.vert]
        C=p[:,:,:2].mean(axis=1)
        self.tree=cKDTree(C)
        self.a=p[:,0];self.b=p[:,1]-p[:,0];self.c=p[:,2]-p[:,0]
        self.det=cross2(self.b,self.c)
        assert self.det.min()>0.,self.det.min()
    def z(self,xy,eps=2.e-7):
        ans=np.full(len(xy),np.nan)
        for n in [23,95,len(self.a)]:
            ii=np.flatnonzero(~np.isfinite(ans))
            if not len(ii):break
            for k in range(0,len(ii),2000 if n<100 else 128):
                m=ii[k:k+(2000 if n<100 else 128)]
                j=self.tree.query(xy[m],min(n,len(self.a)))[1]
                x=xy[m,None,:]-self.a[j,:2]
                u=cross2(x,self.c[j])/self.det[j];v=cross2(self.b[j],x)/self.det[j]
                sel=(u>=-eps)&(v>=-eps)&((u+v)<=(1+eps))
                ok=np.any(sel,axis=1)
                a=np.arange(len(m))[ok];b=sel.argmax(axis=1)[ok]
                ids=j[a,b]
                ans[m[ok]]=self.a[ids,2]+u[a,b]*self.b[ids,2]+v[a,b]*self.c[ids,2]
        return ans
    def limite(self):
        count=Counter(aristas(self.f))
        assert max(count.values())==1
        return set((tuple(self.v[a]),tuple(self.v[b]))for a,b in count if (b,a)not in count)
    def medir(self):
        k=np.flatnonzero(~self.vert)
        u=T[-1];w=N[-1]
        longitudinal=-(self.normal[k,:2]@u)/self.det
        transversal=-(self.normal[k,:2]@w)/self.det
        inv=longitudinal<0.
        return dict(vertices=len(self.v),caras=len(self.f),verticales=int(self.vert.sum()),
          limite=len(self.limite()),area_xy_total=round(np.sum(self.det)*.5,9),area_vertical=round(np.linalg.norm(self.normal[self.vert],axis=1).sum()*.5,8),
          area_xy_min_m2=float(np.min(self.det)*.5),area_min_m2=float(np.linalg.norm(self.normal,axis=1).min()*.5),
          pendientes_longitudinales=cuant(longitudinal),pendientes_transversales=cuant(transversal),
          caras_en_contrapendiente=int(inv.sum()),area_en_contrapendiente_m2=round(self.det[inv].sum()*.5,8))
class Injerto:
    def __init__(self,r,clave='base',fondos=.53,trans=.14,paso=.13,precision=.0001,modo='absoluto',parte=1.,regular=0.,radio_fila=.08):
        self.informe=r;self.parte=parte;self.regular=regular;self.radio_fila=radio_fila
        self.m=Estimacion.importar(r['estimacion'])
        self.modo=modo;self.fondos=fondos;self.trans=trans;self.paso=paso;self.precision=precision
        self.inicial=Malla(P2,False)
        self.recortes=[]
        self.k=clave
        for j,g in enumerate(r['variantes'][clave]['casos']):
            for a,b in g['ensayo']:
                self.recortes.append((j,a,b))
        assert len(self.recortes)>0
    def xy(self,j,d,h):
        t=self.m.salto(d)[:,j]+h
        return fijar(t,d)
    def trazas(self):
        V,F=calcular_base(P2)
        lineas=[sg.LineString([V[a,:2],V[b,:2]])for a,b in set(tuple(sorted(x))for x in aristas(F))]
        original=sg.union_all([sg.Polygon(v[:,:2])for v in V[F]])
        self.piezas=[]
        for j,a,b in self.recortes:
            d=np.linspace(a,b,int(np.ceil((b-a)/self.paso))+1)
            ancho=min(.36*(b-a),self.trans)
            d=np.unique(np.round(np.r_[d,a+ancho,b-ancho],6))
            # Los dos cortes forman una transición de final de prueba. No son una pieza física.
            d=np.delete(d,1+np.flatnonzero(np.diff(d)<.018))
            if min(abs(d))>.024 and a<0<b:d=np.sort(np.r_[d,0.])
            h=self.fondos*np.array([-1.,-.8,-.55,-.34,-.15,0.,.15,.34,.55,.8,1.])
            xy=np.stack([self.xy(j,d,t)for t in h],axis=0)
            interior=sg.Polygon(np.vstack([xy[0],xy[1:,-1],xy[-1,-2::-1],xy[-2:0:-1,0]]))
            assert original.contains(interior),('Desborde de la malla',j,a,b,interior.difference(original).area)
            for p in xy:lineas.append(sg.LineString(p))
            for p in xy.transpose(1,0,2):lineas.append(sg.LineString(p))
            self.piezas.append(dict(n=j+1,intervalo_d=[a,b],d=red(d,6),h=red(h,6),arista_xy=red(xy[5],7),
                area_m2=round(interior.area,6),transicion=round(ancho,6),longitud_m=round(sg.LineString(xy[5]).length,6)))
        return lineas,original
    def planta(self):
        lineas,anterior=self.trazas()
        todos=sg.union_all(lineas,grid_size=self.precision)
        partes=list(sg.get_parts(sg.polygonize(sg.get_parts(todos))))
        assert abs(sum(p.area for p in partes)-anterior.area)<1.e-7
        vs=[];ids={};tri=[]
        for g in partes:
            fran=[g] if len(g.exterior.coords)==4 and not g.interiors else list(sg.get_parts(sg.constrained_delaunay_triangles(g)))
            for c in fran:
                q=list(sg.orient_polygons(c).exterior.coords)[:-1];assert len(q)==3
                fila=[]
                for xy in q:
                    a=tuple(np.round(xy,8))
                    if a not in ids:ids[a]=len(vs);vs.append(a)
                    fila.append(ids[a])
                tri.append(fila)
        self.plan=np.array(vs);self.faces=np.array(tri,int)
        self.z0=self.inicial.z(self.plan)
        assert np.all(np.isfinite(self.z0))
    def altura(self):
        xy=self.plan;f=self.faces
        s,e=recta(xy).T;t,d=referir(s,e)
        h=self.m.desnivel(s,e)
        cent=xy[f].mean(axis=1)
        htri=self.m.desnivel(*recta(cent).T)
        # Un mismo punto en planta solo se duplica donde los dos planos de piedra están separados.
        abajo=self.z0.copy();arriba=self.z0.copy();en_seam=np.full(len(d),-1);rr=np.zeros(len(d))
        todas=np.full(len(d),-1)
        for j,a,b in self.recortes:
            eps=1.6*self.precision
            m_h=h[:,j]
            dentro=(abs(m_h)<self.fondos-eps)&(d>a+eps)&(d<b-eps)
            idx=np.flatnonzero(dentro)
            # Para cada sección se comprueba la curva del plano cenital.
            ancho=min(.36*(b-a),self.trans)
            peso=suave((self.fondos-abs(m_h))/(self.fondos*.86))*suave(np.minimum(d-a,b-d)/ancho)
            rr[idx]=peso[idx]
            en_seam[dentro&(abs(m_h)<eps)]=j
            todas[dentro]=j
            base_m=self.m.fondo(s,e)+np.sum(self.m.altura[:j])
            alto_m=base_m+self.m.altura[j]
            if self.regular:
                d1=d[idx]
                eje=self.xy(j,d1,0.)
                ref=self.inicial.z(eje)
                assert np.all(np.isfinite(ref))
                corr=self.regular*(ref-(base_m[idx]+alto_m[idx])*.5+m_h[idx]*(self.m.b[1]/4.))
                base_m[idx]+=corr;alto_m[idx]+=corr
            if self.parte!=1.:
                centro=self.m.altura[j]*(1.-self.parte)*ndtr(m_h/self.radio_fila)
                base_m+=centro
                alto_m-=self.m.altura[j]*(1.-self.parte)-centro
            if self.modo=='intermedio':
                # Ajuste local de nivel. Altura del canto intacta.
                medio=(base_m+alto_m)*.5
                corr=np.clip(self.z0-medio,-.025,.025)*np.exp(-.5*(m_h/.046)**2)
                base_m+=corr;alto_m+=corr
            abajo[idx]+=peso[idx]*(base_m[idx]-self.z0[idx])
            arriba[idx]+=peso[idx]*(alto_m[idx]-self.z0[idx])
        i=np.arange(len(self.z0))
        lado=h[i,np.maximum(todas,0)]>0
        z=np.where(lado,arriba,abajo)
        z2=z.copy()
        j=(en_seam>=0)&(np.abs(arriba-abajo)>.000045)
        self.seams=j
        z[j]=abajo[j];z2[j]=arriba[j]
        v=np.c_[self.plan,z].tolist()
        fa=f.copy();indice=np.where(j,np.cumsum(j)-1+len(v),i)
        v.extend(np.c_[self.plan[j],z2[j]].tolist())
        for it in range(len(f)):
            for l in range(3):
                q=f[it,l]
                if j[q]and htri[it,en_seam[q]]>=0:fa[it,l]=indice[q]
        # Enfrentar los bordes de las dos capas. En los extremos de recorte la cara
        # converge a la rasante original para no prolongarse donde no hay soporte.
        bordes={};verticales=[]
        for face,plan in zip(fa,f):
            for a,b in ((0,1),(1,2),(2,0)):
                u,w=plan[a],plan[b]
                if (w,u)in bordes:
                    A,B=bordes.pop((w,u));C,D=face[a],face[b]
                    if A!=D or B!=C:
                        assert (j[u]or j[w])and v[A][:2]==v[D][:2]and v[B][:2]==v[C][:2]
                        if A!=D:verticales.append([B,A,D,1])
                        if B!=C:verticales.append([B,D,C,1])
                else:bordes[(u,w)]=face[a],face[b]
        self.icota=rr>0
        self.xyz=np.round(np.asarray(v),8)
        self.tri=np.vstack([np.c_[fa,np.zeros(len(fa),int)],verticales]).astype(int)
        self.ids_fila=todas
        self.zb=abajo;self.za=arriba
        self.etiqueta=en_seam
        self.pieza=dict(celdas=P2['celdas'],vertices=self.xyz.tolist(),triangulos=self.tri.tolist())
    def comprobar(self):
        self.planta();self.altura()
        p=self.pieza;orig=Malla(P2);nueva=Malla(p)
        self.new=nueva
        assert orig.limite()==nueva.limite(),(len(orig.limite()),len(nueva.limite()))
        assert abs(nueva.det.sum()-orig.det.sum())<1.e-6
        assert np.count_nonzero(nueva.vert)==sum(t[3]for t in p['triangulos'])
        assert not np.any(nueva.normal[nueva.vert,:2]@T[-1]>=0.),'reverso en arista'
        previo=orig.z(nueva.v[:,:2])
        assert np.all(np.isfinite(previo))
        delta=nueva.v[:,2]-previo
        zonas=[]
        for j in np.unique(self.etiqueta[self.etiqueta>=0]):
            k=self.etiqueta==j
            zonas.append(dict(n=j+1,vertices=int(k.sum()),cotas_bajas=cuant((self.zb-self.z0)[k]),cotas_altas=cuant((self.za-self.z0)[k]),
                altura_m=cuant((self.za-self.zb)[k])))
        return dict(anterior=orig.medir(),nuevo=nueva.medir(),delta=cuant(delta),piezas=self.piezas,zona=zonas)
def muestras(nueva,v,src):
    orig=Malla(P2)
    i=v.ventana(76.25,89.5,-3.5,3.5)
    j=np.flatnonzero(i)
    x=v.xy[i];z=v.z[i]
    old=orig.z(x);new=nueva.z(x);k=np.isfinite(old)
    assert np.array_equal(k,np.isfinite(new))
    def grupo(g):
        a=old[g]-z[g];b=new[g]-z[g]
        if not len(a):return dict(n=0)
        d=abs(b)-abs(a)
        return dict(original=media_m(a),ensayo=media_m(b),mejoran_1mm=int((d<-.001).sum()),
            empeoran_1mm=int((d>.001).sum()),peor=round(float(max(d)),6))
    return dict(todos=grupo(k),ajuste=grupo(k&np.isin(j,src['indice_estimacion'])),simples=grupo(k&v.sencillo[j]),
        reservados=grupo(k&~np.isin(j,src['indice_estimacion'])),multiples=grupo(k&~v.sencillo[j]),alterados=grupo(k&(abs(old-new)>.001)))
def principal():
    r=leer(D/'Respaldo.json')
    opts=json.loads(os.getenv('MALLA','{"regular":1.0,"trans":0.24}'))
    obj=Injerto(r,**opts)
    c=obj.comprobar()
    print('firme inicial',c['anterior']);print('propuesta',c['nuevo']);print('deltas',c['delta'])
    med=muestras(obj.new,nuevo(),r)
    c.update(contraste=med,opciones=opts,partida=sha(PL/'Perfil_2.json'),apoyos=sha(D/'Respaldo.json'))
    print(med)
    salvar('Visible.json',obj.pieza)
    c.update(sha256=sha(D/'Visible.json'),aviso='Sustitución óptica en una copia de la rasante. Los planos a plomo no se utilizan para resolver la posición del pie. Prueba sin activar.')
    salvar('Prueba_visible.json',c)
if __name__=='__main__':principal()
