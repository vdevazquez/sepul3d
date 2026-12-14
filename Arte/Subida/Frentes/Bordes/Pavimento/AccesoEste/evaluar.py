"""Controles cruzados del apoyo en tierra y del encuentro con el ábside."""
from encaje import *
from plano import *
from optica import Camara
from scipy.ndimage import map_coordinates
def cuantiles(a):
    a=np.array(a);return q(np.nanquantile(a,[0,.5,.9,1]))
def medidas(a):
    a=np.array(a);return dict(n=int(np.isfinite(a).sum()),rango_med_p90=q(np.nanquantile(a,[0,.5,.9,1])))
def estudiar(g0,g,A):
    ps=muestras();e=ps[:,1];u=xy(ps)
    antes=interp(g0,u);despues=interp(g,u)
    k=((e>=1.6)&(e<=3.5))|((e>=4.8)&(e<=5.8))
    V=calcular(A,ps)
    estaciones=[]
    for ix in np.where(k)[0]:
        d=np.array([[v[25][ix],v[28][ix]] for v in V.values()])
        assert not np.isnan(d).any()
        estaciones.append(dict(se=q(ps[ix]),xy=q(u[ix]),malla=q(antes[ix]),ensayo=q(despues[ix]),
          mediana_25_28=q(np.median(d,axis=0)),min_max=q([d.min(),d.max()])))
    controles={}
    for nombre,v in A.items():
        f=controles[nombre]={}
        for n in (25,28):
            c=restituir(n,v)
            def error(z):
                x,y=c.proyectar(np.c_[ps[k],z[k]]).T
                t,r=np.array(VENTANAS[n]).T
                return y-np.interp(x,t,r)
            a=error(antes);b=error(despues)
            val=V[nombre][n]
            m1=abs(antes[k]-val[k]);m2=abs(despues[k]-val[k])
            f[n]=dict(error_abs_px_antes=cuantiles(abs(a)),error_abs_px_despues=cuantiles(abs(b)),
               error_abs_m_antes=cuantiles(m1),error_abs_m_despues=cuantiles(m2),
               ganan=int((abs(b)<abs(a)).sum()),pierden=int((abs(b)>abs(a)).sum()))
        if '4'in v['camaras']:
            t=v['camaras']['4']
            c=Camara(np.r_[t['centro_sez'],t['angulos']],[t['f'],t['k']],4,np.array(t['centro_px'])-[480,319])
            def recorte(z):
                x,y=c.proyectar(np.c_[ps[k],z[k]]).T
                # La última huella inferior oculta el zócalo. Solo marca un límite visual.
                valido=(x>=320)&(x<402)
                return y[valido]-np.interp(x[valido],[320,402],[534.,532.])
            a=recorte(antes);b=recorte(despues)
            f[4]=dict(antes_px=cuantiles(a),despues_px=cuantiles(b),n=len(a),n_previo_sobre_limite=int((a< -3).sum()),n_ensayo_sobre_limite=int((b< -3).sum()))
    def sensibilidad(mm):
        m=ps.copy();m[:,0]+=mm
        variaciones={}
        for n in [25,28]:
            tr=[]
            for nombre,v in A.items():
                f,_=resolver(v,n,*m.T)
                j=(e>=2.4)&(e<=3.1)
                tr.extend(f[j].tolist())
            variaciones[n]=medidas(tr)
        return variaciones
    return dict(ventanas=VENTANAS,estaciones=estaciones,variantes=controles,
                desplazamiento_s={str(x):sensibilidad(x)for x in [-.2,-.1,0.,.1,.2]})
def respecto_mdt(z,observaciones):
    # Repetir exactamente el peso de la cuadrícula PNOA, antes del redondeo en centímetros.
    dem=np.array(leer('../../../../../../BaseOriginal/Base_Sepulveda/MDT05.json'))-900.
    xy=np.array([d['xyz'][:2] for d in observaciones])
    h0=np.array([d['xyz'][2] for d in observaciones])
    g0=rejilla();g=vertices(g0,z,fit(z)[0])[0]
    h1=interp(g,xy)
    assert np.max(abs(interp(g0,xy)-h0))<.0001
    ans=[]
    cloud=z.w.xy[z.w.c==2];tree=cKDTree(cloud)
    for d,p,a,b in zip(observaciones,xy,h0,h1):
        i,j=int((152.5-p[1])*2),int((152.5+p[0])*2)
        x0=.5*j-152.5;y0=152.5-.5*i
        pts=np.array([[x0,y0],[x0,y0-.5],[x0+.5,y0],[x0+.5,y0-.5]])
        prev=map_coordinates(dem,[(747.5-pts[:,1])/5,(747.5+pts[:,0])/5],order=1)
        dist,ix=tree.query(pts,7);m=np.median(z.w.z[z.w.c==2][ix],axis=1)
        assert (dist[:,0]>1.42).all()
        alfa=pesos((3.5-dist[:,0])/2.3)
        matriz=np.round(m*alfa+prev*(1-alfa),2)
        assert abs(matriz-interp(g0,pts)).max()<1.e-8
        u=2*(y0-p[1]);v=2*(p[0]-x0)
        areas=np.array([1-u-v,u,v,0]if u+v<=1 else[0.,1-v,1-u,u+v-1])
        ans.append(dict(vista=d['vista'],pixel=d['pixel'],xy=p.tolist(),peso_mdt=q(areas@(1-alfa)),pesos_nodos=q(1-alfa),
            cota_mdt=q(areas@prev),mediana_proxima=q(areas@m),original=q(a),retal=q(b),distancia=tree.query(p)[0]))
    return ans
def sensibilidad(z,g0,g):
    entradas={}
    posiciones=np.array([[3.46,1.6],[3.64,2.4],[3.88,3.5],[4.68,4.9],[5.64,5.8],[3.087,.579],[2.954,.271]])
    x=xy(posiciones);base=interp(g,x)
    def extra(nombre,limites=None,sin=None,**kwargs):
        p,f=fit(z,*(()if limites is None else (limites,)),extra=sin)
        u,h=vertices(g0,z,p,**kwargs)
        entradas[nombre]=dict(coef=f['coef'],n=f['n'],rango_cambio=q([np.min(u-g0),np.max(u-g0)]),
             altura=q(interp(u,x)),diferencia=q(interp(u,x)-base))
    extra('principal');extra('solo_simple',sin=z.n==1);extra('sin_cuatro_del_pie',sin=z.e>2.65)
    for j in range(6):
        e0=2.4+.5*j
        extra('sin_banda_'+str(j),sin=(z.e<e0)|(z.e>=e0+.5))
    extra('faja_amplia',(-2.5,3.,2.4,6.0));extra('faja_corta',(-1.8,2.5,2.4,5.0))
    extra('sin_inclinacion_detras',beta=0.);extra('con_pendiente_principal',beta=fit(z)[0][1])
    extra('inicio_sigmoide_antes',df=3.95);extra('inicio_sigmoide_despues',df=4.45)
    extra('distancia_hasta_apoyo_1_45',di=1.45);extra('distancia_hasta_apoyo_1_85',di=1.85)
    extra('limite_oculto_0_45',lim=.45);extra('limite_oculto_0_60',lim=.6)
    return dict(se=q(posiciones),variantes=entradas)
def ejecutar(archivo):
    z=Zona(archivo);g0=rejilla();m,a=fit(z);g,h=vertices(g0,z,m);b=perfil(z)[1]
    patch=retal(g0,g,z)
    assert json.loads(json.dumps(patch))==leer('Rasante_estudio.json')
    assert json.loads(json.dumps(ajustar(g0)))==leer('Encaje_estudio.json')
    opt=estudiar(g0,g,leer('../OpticaPuertas/Ajustes.json')['E'])
    rayos=leer('../Rayos_portico.json')['muestras'];pts=[t for t in rayos if t['nombre']=='punta gris']
    prev=respecto_mdt(z,pts)
    apoyo_c2=z.w.xy[z.w.c==2]
    sens=sensibilidad(z,g0,g)
    piezas=volumenes()
    assert piezas==leer('Prismas_estudio.json')
    assert json.loads(json.dumps(bolsa()))==leer('Reserva_estudio.json')
    sujeto=apoyo(z,g0,g)
    resumen=dict(copia_nube_sha256=sha256(Path(archivo).read_bytes()).hexdigest(),credito=D['creditos'],n_c2=len(apoyo_c2),sha_fuentes={str(p):sha256((R/p).read_bytes()).hexdigest()for p in ['../OpticaPuertas/Geometria.json','../OpticaPuertas/Ajustes.json','../Rayos_portico.json','../../../../../Nube/suelo2025.json','Rasante_estudio.json','Encaje_estudio.json']},
        principal=a,costado=b,origen_gris=prev,terreno=h,malla=contorno(patch),apoyos_sin_encaje=sujeto,pendientes=prueba(z,g0,g),
        sensibilidad=sens,contraste=opt)
    print(prev);print(resumen['malla']);print(opt['variantes']['comun'])
    if '--guardar'in sys.argv:guardar('Control_levante.json',resumen)
if __name__=='__main__':ejecutar(sys.argv[1])
