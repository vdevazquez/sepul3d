"""Portada de acceso desde Campo de la Virgen.
Anchos y niveles según Camaras.json. La rejería, los remates y los motivos
de talla son de ensayo. Se ofrece una variante con la hoja izquierda recogida.
"""
from taller_pena import *
eje=10.318
def farol(x,d,z,sgn):
    # Brazo, cerramiento piramidal y sombrerete del aplique de fachada.
    color=col('2b302e')
    B(x-.039,x+.039,d-.051,d+.045,z-.875,z+.088,color,'Metal')
    M.pipe([(x,d,z-.771),(x,d+.377,z-.349),(x,d+.392,z-.211)],.025,color,res=5)
    M.pipe([(x,d,z-.381),(x,d+.293,z-.381),(x,d+.381,z-.262)],.018,color,res=5)
    def base(h,l):return [(x+a*l,d+.403+b*l,h)for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    A=base(z-.247,.108);C=base(z+.169,.183)
    M.prism(A,C,col('a7aaa0'),'Cristal')
    for p,q in zip(A,C):D(p,q,.017,color,res=5)
    for a,b,r,R in [(-.283,-.23,.093,.132),(.149,.201,.217,.227),(.193,.351,.218,.048)]:
        M.prism(base(z+a,r),base(z+b,R),color,'Metal')
    M.sphere((x,d+.403,z+.393),.047,color,'Metal',8,4)
def reja(x,z):
    # La luz de la portada mide alrededor de 2.67 m. La cota real de la bisagra
    # y el giro de las dos hojas dependen de la fecha de la fotografía.
    r=1.328;d=-1.195
    for a in [x-r,x,x+r]:
        B(a-.053,a+.053,d-.091,d+.061,77.072,z+.031,forja,'Metal')
    B(x-r,x+r,d-.068,d+.028,79.393,79.507,forja,'Metal')
    B(x-r,x+r,d-.057,d+.046,z-.198,z-.112,sombra,'Metal')
    B(x-r,x+r,d-.019,d+.053,z-.063,z+.014,forja,'Metal')
    # Una hoja vista de frente y otra girada. Se aprecia el dintel interior.
    for hoja in [0,1]:
        if not hoja:frente()
        else:paño((x-r,-d),(x-r+.084,2.532))
        t=0 if hoja else x
        y=.0 if hoja else d
        B(t+.014,t+r-.007,y-.055,y+.054,77.079,77.295,forja,'Metal')
        for q in [.03,r-.039]:B(t+q-.046,t+q+.046,y-.043,y+.062,77.138,79.436,forja,'Metal')
        for i in range(1,8):
            a=t+r*i/8
            B(a-.021,a+.021,y-.017,y+.018,77.166,79.421,forja,'Metal')
            for signo in [-1,1]:
                B(a+.046*signo-.007,a+.046*signo+.007,y-.012,y+.024,78.111,78.322,forja,'Metal')
            for altura in [78.095,78.326]:B(a-.052,a+.052,y-.008,y+.022,altura,altura+.014,forja,'Metal')
        B(t+.045,t+r-.045,y-.061,y+.018,79.318,79.428,forja,'Metal')
        D((t+.1,y+.055,78.078),(t+.1,y+.055,78.369),.021,hierro,res=6)
    frente()
    for lado in [-1,1]:
        for i in range(5):
            a=x+lado*(.203+i*.231)
            # Dos arcos de elipse opuestos componen cada rombo.
            for sg in (-1,1):
                trazado=[(a+sg*.181*sin(pi*j/10),79.477+j*.1171)for j in range(11)]
                forma=trazado+[(b+.031,h)for b,h in trazado][::-1]
                M.plate(forma,d,d+.035,variacion(forja,.95,1.21),'Metal')
    # Abanico con calados y varillas siguiendo los radios del arco.
    for r0 in [1.32,.522,.568]:
        baqueton(x,d+.025,z,r0,r0,.022,forja,'Metal',n=32,res=5)
    for i in range(11):
        a=(i+.5)*pi/11
        def giro(rad,b):
            return x+rad*cos(a)-b*sin(a),d+.01,z+rad*sin(a)+b*cos(a)
        for lado in [-1,1]:
            D(giro(.563,.047*lado),giro(1.115,.102*lado),.023,forja,res=5)
        M.pipe([giro(1.114+.111*sin(j*pi/6),.102*cos(j*pi/6))for j in range(7)],.024,forja,res=5)
        if i:
            a=i*pi/11
            D(giro(.556,.0),giro(1.216,.0),.018,forja,res=5)
            D(giro(1.116,0),giro(1.255,0),.044,forja,res=4,r2=.005)
    for sg in [-1,1]:
        M.pipe([(x+sg*a,d+.024,z+b)for a,b in [(0,.179),(.118,.423),(.155,.272),(.245,.12),(.335,.064),(.412,.112),(.354,.154)]],.018,forja,res=5)
        D((x+sg*.024,d+.024,z+.124),(x+sg*.037,d+.024,z+.324),.017,forja,res=5)
def remate(x,v,z,r):
    D((x,v,z-.176),(x,v,z+.106),r*.621,ceniza,'Piedra',8,r2=r*.482)
    M.sphere((x,v,z+.104+r*.722),r,ceniza,n=12,k=6)
def entrada():
    frente()
    pared('portal',-.497,-1.147,piedra,fina)
    x=eje;z=80.829
    # La clase 2 alcanza la alineación del Catastro antes de la primera tabica.
    # El fondo se ha retraído respecto al primer tanteo. Ver campo.py.
    for a,b,v,w,h in read(aqui/'Piezas.json')['portal']:
        B(a,b,-w,-v-.021,76.176,h-.039,ceniza,mu)
        B(a-.001,b+.001,-w,-v,h-.046,h,variacion(cal))
    for sg in [-1,1]:
        a=x+sg*2.886
        B(a-.321,a+.321,-.596,.45,75.59,83.712,scale(ceniza,.939),mu)
        B(a-.235,a+.235,.129,.538,77.294,83.744,ceniza,mu)
        B(a-.346,a+.346,.044,.582,75.536,77.176,ceniza,fina)
        cornisa(a-.296,a+.296,.472,77.36,.166,ceniza)
        for h in [79.565,80.868,83.695]:cornisa(a-.282,a+.282,.487,h,.105,ceniza)
        B(a-.221,a+.221,.008,.481,83.72,84.012,ceniza,mu)
        remate(a,.269,84.012,.179)
        farol(a,.537,80.794,sg)
        # Despiece escalonado de las jambas entre el vano y las pilastras.
        b=x+sg*1.347
        B(b,b+sg*1.378,-.586,-.038,76.293,z+.073,variacion(piedra,.931,1.052),fina)
        for i,(r,h,p)in enumerate([(1.35,.373,-.094),(1.72,.321,-.004),(2.035,.307,.098),(2.34,.238,.179)]):
            t=x+sg*(r+.5*h)
            B(t-.5*h,t+.5*h,-.577,p,76.44,z,variacion(piedra,.927,1.056),fina)
            B(t-.518*h,t+.518*h,-.562,p+.041,76.433,77.515,ceniza,fina)
            dintel(t,p-.01,z+.026,h*.5,.087)
            if i<2:dintel(t,p,79.571,h*.518,.094)
            if i>=1:columna(t,p,77.371,z,.118 if i==1 else .099,piedra)
        B(b+sg*.019,b+sg*.42,-.038,.017,79.409,79.482,marco)
        D((a,.541,77.308),(a,.541,83.568),.042,ceniza,'Piedra',7)
        B(a-.269,a+.269,-.278,.499,83.58,83.789,ceniza,fina)
    remate(10.318,-2.573,84.838,.169)
    # Volutas y decoración a relieve. Los motivos de figuración no se reconstruyen.
    for i,(r,g,d)in enumerate([(1.335,.139,-.086),(1.463,.332,-.018),(1.789,.219,.056),
                                    (2.002,.229,.127),(2.225,.17,.157),(2.385,.145,.186)]):
        dovelas(x,z,r,r,g,-.579,d,marco,21+2*i)
        baqueton(x,d+.005,z,r+g-.018,r+g-.018,.033 if i!=2 else .072,marco,n=40)
        if i==1:
            for j in range(23):
                a=(j+.5)*pi/23
                t=x+1.62*cos(a);h=z+1.62*sin(a)
                D((t,d-.012,h),(t,d+.029,h),.064,variacion(sil),'Piedra',6,r2=.081)
                for k in range(4):
                    b=k*pi*.5+a
                    t0=t+.086*cos(b);h0=h+.086*sin(b)
                    D((t0,d-.012,h0),(t0,d+.038,h0),.043,variacion(marco),'Piedra',5,r2=.026)
        if i==3:
            for j in range(65):
                a=(j+.5)*pi/65
                t=x+2.123*cos(a);h=z+2.123*sin(a)
                D((t,d-.014,h),(t,d+.036,h),.042,variacion(piedra),'Piedra',5,r2=.026)
    B(7.134,13.538,-.514,.031,83.532,83.661,ceniza,fina)
    cornisa(7.067,13.629,.007,83.596,.145,ceniza)
    reja(x,z)
    # Arcos transversales observados sobre el alero de las galerías.
    for a in [7.132,13.522]:
        paño((a,0),(a,1))
        pared('boveda',.164,-.154,piedra,fina)
        t,r,p,z,h,n=P['muros']['boveda']['huecos'][0]
        for sg in [-1,1]:
            dovelas(t,z,r,h,.251,-sg*.015,sg*.176,marco,17)
            columna(t+r*sg,0,77.069,z,.15,piedra)
        for u in [.739,4.804]:B(u-.214,u+.214,-.284,.284,76.938,80.62,piedra,fina)
    frente()
    for j in range(6):
        d=-.746-.772*j
        B(7.37,13.315,d-.111,d+.112,83.231,83.729,nogal,'Madera')
    B(7.342,13.334,-4.986,-.681,83.522,83.751,pino,'Madera')

