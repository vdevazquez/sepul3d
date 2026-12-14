"""Contraste de una sección oriental sobre el remuestreo de Terraza.csv.gz.
Se modela una sola cara de estudio donde hay apoyos independientes a varias alturas.
"""
from terraza import *
from scipy.special import expit
D=json.loads((R/'Terraza.json').read_text())
T=Tramo(D['referencia'])
G=T.s[1]
s,e,z,d,clase,h,r,m,grupo=np.loadtxt(R/'Terraza.csv.gz',skiprows=1,delimiter=',').T
def alta(s,e=0.):return altura(s,e,*params(D['plataforma']))
def baja(s,e=0.,modelo=1):return altura(s,e,*params(D['pie'][str(modelo)]))
def interior(s,e=0.):return alta(s,e)+altura(s,e,*params(D['remate'][1]))
def vertice(s,e):return T.xy(np.asarray(s),-np.asarray(e))
def lado(k,t):
    sec=(s>=k)&(s<t)
    return sec
def ajuste_cara(k,v,p=1):
    q=k&(z>baja(s,e,p)+.14)&(d<-.08)&(e>-.01)&(e<.88)
    return q if v=='todos'else q&(m==1)if v=='simples'else q&(r==m)
def valores(x):return qs(x)if np.size(x)else None
def cara(k,s0):
    a=np.column_stack([np.ones(cantidad(k)),s[k]-s0,-d[k]])
    b=e[k]
    sol=minimo(a,b,.022)
    return sol,b-a@sol
def pruebas(a,b,j,tipo):
    sel=ajuste_cara(lado(a,b),tipo,j)
    u=.5*(a+b)
    if cantidad(sel)<4:return dict(n=cantidad(sel))
    p,res=cara(sel,u)
    def dejar(t):
        k=sel&~t
        if cantidad(k)<4:return None
        f,r=cara(k,u)
        fuera=sel&t
        err=e[fuera]-(f[0]+f[1]*(s[fuera]-u)-f[2]*d[fuera])
        return f,err
    mh=[];pred=[]
    for i in np.arange(a,b):
        o=dejar(lado(i,i+1))
        if o is None or not len(o[1]):continue
        mh.append(o[0]);pred.extend(o[1])
    vh=[];pred_v=[]
    for i in np.arange(0.,5.,1.):
        o=dejar((-d>=i)&(-d<i+1))
        if o is None or not len(o[1]):continue
        vh.append(o[0]);pred_v.extend(o[1])
    def omitir(h,p):
        if len(h)<1:return None
        h=np.array(h)
        return dict(n=len(h),e_a_nivel=qs(h[:,0]),de_por_desnivel=qs(h[:,2]),error=errors(np.array(p)))
    return dict(n=cantidad(sel),coef=q(p,6),s_centro=u,vertiente_grados_desde_vertical=q(np.degrees(np.arctan(p[2]))),longitud_en_s_m=qs(s[sel]),altura_relativa_m=qs(d[sel]),
        error_ortogonal_planta=errors(res),sin_un_metro=omitir(mh,pred),sin_una_banda_de_altura=omitir(vh,pred_v),
        clases={int(i):cantidad(sel&(clase==i))for i in np.unique(clase[sel])})
def forma(x,p,doble,ancho=.058):
    # Dos transiciones de cota frente a una sola. El ancho de suavizado es auxiliar.
    t=p[0]*expit((x-p[1])/.019)
    if doble:t=t+p[2]*expit((x-p[3])/ancho)
    return t
def ajuste_seccion(k,doble,ancho=.058):
    a=np.array([.53,-.025,.24,-.45])if doble else np.array([.74,-.025])
    lo=[.0,-.26,0.,-.66]if doble else [.0,-.58]
    hi=[1.15,.20,.60,-.18]if doble else [1.15,.20]
    res=least_squares(lambda p:forma(e[k],p,doble,ancho)-d[k],a,bounds=(lo,hi),loss='soft_l1',f_scale=.025,max_nfev=260)
    if not res.success:raise ArithmeticError('La transición interior no converge con estos apoyos')
    return res.x
def seccion(a,b):
    k=lado(a,b)&(e>=-.90)&(e<=.305)&(d>-.095)&(d<.93)&(m==1)&(h>=4000)
    out=dict(n=cantidad(k))
    for doble in [False,True]:
        p=ajuste_seccion(k,doble)
        d0=forma(e[k],p,doble)-d[k]
        cortes=[];err=[]
        for i in np.arange(a,b):
            reducido=k&~lado(i,i+1)
            fuera=k&lado(i,i+1)
            if not fuera.any():continue
            pp=ajuste_seccion(reducido,doble)
            cortes.append(pp);err.extend(forma(e[fuera],pp,doble)-d[fuera])
        res=dict(parametros=q(p,5),error=errors(d0),sin_un_metro=errors(np.array(err)),parametros_sin_un_metro=[qs(x)for x in np.array(cortes).T])
        if doble:res['otras_escalas']={b:q(ajuste_seccion(k,doble,b),5)for b in [.032,.043,.074,.090]}
        out['dos_cambios'if doble else'un_cambio']=res
    return out
def contorno_fisico(tramos):
    # La propuesta se detiene en los primeros y últimos puntos de cara directa.
    modelo=tramos[2]
    p=np.array(modelo['cara']['simples']['coef']);a,b,c=p
    medio=modelo['cara']['simples']['s_centro']
    primero,ultimo=modelo['cara']['simples']['longitud_en_s_m'][::4]
    perfil=np.array(modelo['interior']['dos_cambios']['parametros'])
    s=np.linspace(primero,ultimo,int(np.ceil((ultimo-primero)/.28))+1)
    Z=alta(s)
    # Intersecciones analíticas de la directriz exterior con ambos ajustes.
    S=a+b*(s-medio)
    H0=params(D['plataforma'])[1][-1]
    L0=params(D['pie']['1'])[1][-1]
    U0=params(D['remate'][1])[1][-1]
    pie_e=(S+c*(Z-baja(s)))/(1.-c*(H0-L0))
    remate_e=(S+c*(Z-interior(s)))/(1.+c*U0)
    pie_Z=baja(s,pie_e)
    remate_Z=interior(s,remate_e)
    h_fig=perfil[2]
    # Distancias de corte en la zona de transición interior. No hay superficies horizontales impuestas.
    curvas=[]
    for v in [-.82,-.64,-.57,-.50,-.45,-.40,-.35,-.26,-.18,-.13,-.10,-.07,-.04,-.01,.02,.05,.08,.11]:
        if v>remate_e.min()-.05:continue
        alto=interior(s,v)
        y=alta(s,v)
        bancada=h_fig*expit((v-perfil[3])/.058)
        delta=bancada+((alto-y)-bancada)*expit((v-perfil[1])/.019)
        curvas.append((s*0.+v,y+delta))
    curvas.extend([(remate_e,remate_Z),(pie_e,pie_Z)])
    P=np.array([np.c_[vertice(s,u),z]for u,z in curvas]).transpose(1,0,2)
    # Terreno actual sin aplicar este ejercicio. Se verifica si el terreno ocultaría cada fracción de la cara en este sector.
    medida=[]
    for f in [.05,.25,.5,.75,.95]:
        ref=pie_Z+(remate_Z-pie_Z)*f
        base=pie_e+(remate_e-pie_e)*f
        z_actual=M.suelo(vertice(s,base+.025))
        medida.append(dict(fraccion=f,oculto_por_terreno=cantidad(z_actual>ref),terreno_menos_malla_m=qs(z_actual-ref)))
    exterior=vertice(s,pie_e+.25)
    h_grid=M.suelo(exterior)
    h_estim=baja(s,pie_e+.25)
    h_interior=M.suelo(vertice(s,-.82))
    S0=np.column_stack([s,pie_e,pie_Z,remate_e,remate_Z,Z])
    assert (pie_e>remate_e).all() and (pie_Z<remate_Z).all()
    return dict(nombre='Paño oriental de estudio',alcance='Geometría abierta provisional. La hipótesis de sección interior solo comprueba continuidad de cotas. No se emplea para paso, colisión, visibilidad ni accesos. Falta restituir las uniones con el terreno y confirmar el remate a pie.',
        ETRS89_25830_m=[437250,4572050,900],campos=['S','e_pie','Z_pie','e_corona','Z_corona','Z_plataforma_en_cero'],secciones=q(S0,5),xyz_filas=q(P,5),espesor_no_asignado=True,altura_cara_m=qs(remate_Z-pie_Z),
        contraste_terreno_regular=dict(n=len(s),diferencia_exterior_a_25_cm_m=qs(h_grid-h_estim),diferencia_interior_m=qs(h_interior-alta(s,-.82)),ocultacion=medida))
def evaluar():
    fichas=[]
    for a,b,j in [(2.,10.,0),(18.,24.20,1),(24.70,32.,1),(36.,40.,2),(40.,45.,2)]:
        try:interior=seccion(a,b)
        except ArithmeticError as error:interior=dict(incidencia=str(error))
        f=dict(s=[a,b],cara={t:pruebas(a,b,j,t)for t in ['todos','simples','ultimos']},interior=interior)
        fichas.append(f)
        print(a,b,'caras',[(k,q.get('n'),q.get('coef'))for k,q in f['cara'].items()])
        for k,r in f['interior'].items():
            if isinstance(r,dict):print(' ',k,r['parametros'],r['sin_un_metro']['mediana_absoluta_m'])
    variacion=[]
    for a,b,hi,lim,vmin in [(24.70,32.,.8,.14,.08),(24.70,32.,1.,.14,.08),(24.70,32.,1.2,.14,.08),(24.60,32.20,.88,.14,.08),(25.00,31.50,.88,.14,.08),(24.70,32.,.88,.28,.08),(24.70,32.,.88,.14,.35)]:
        k=lado(a,b)&(e>-.01)&(e<hi)&(z>baja(s,e)+lim)&(d< -vmin)&(m==1)
        par,res=cara(k,28.35)
        variacion.append(dict(s=[a,b],max_e=hi,altura_pie_min=lim,profundidad_min=vmin,n=cantidad(k),coef=q(par,5),error=errors(res)))
    P=contorno_fisico(fichas)
    print('Cara',P['altura_cara_m'],'ocultación',P['contraste_terreno_regular'])
    return dict(lectura='En metros respecto al lindero CP, orientación y crédito de Terraza.json. La cara se evalúa por E = C + A × (S − S0) − B × (Z − Z_alta). Los tres coeficientes son C, A y B. El ajuste de dos cambios añade sobre una curva logística de escala 1,9 cm otra de escala 5,8 cm. Los parámetros alternan amplitud vertical y posición E. Se contrasta dejando fuera un metro longitudinal o en altura cada vez.',
         sectores=fichas,sensibilidad_de_cara=variacion,paño=P,credito=D['credito'])
if __name__=='__main__':
    v=evaluar()
    if '--guardar'in sys.argv:guardar('Contencion.json',v)

def exportar_apoyos():
    """Exportar al control numérico de Blender la muestra del ajuste. No son puntos de control independientes."""
    k=ajuste_cara(lado(24.70,32.),'simples')
    xx=vertice(s[k],e[k])
    puntos=np.column_stack([xx,z[k],s[k],e[k],d[k],clase[k],h[k]])
    np.savetxt(R/'Apoyos.csv',puntos[np.argsort(s[k])],delimiter=',',header='x,y,z,s,e,delta_z,clase,intensidad',
               fmt=['%.6f']*6+['%i']*2,comments='')
if __name__=='__main__'and'--guardar'in sys.argv:exportar_apoyos()
