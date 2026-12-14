"""Cabecera románica y adosado oriental.
El tramo más visible tiene como apoyo la vista 22. En las zonas
sin respaldo fotográfico se conserva el volumen con su material base.
"""
from taller_pena import *
def ajedrez(a,b,d,z,n=None):
    if n==None:n=max(1,round((b-a)/.148))
    B(a-.014,b+.014,d-.063,d+.048,z-.217,z-.039,piedra)
    B(a-.014,b+.014,d-.051,d+.087,z-.038,z+.022,sil)
    for fila in range(3):
        h=z-.207+.057*fila
        for i in range(n):
            t=a+(b-a)*(i+.25+.5*(fila%2))/n
            B(t-.032,t+.032,d+.043,d+.085,h,h+.054,variacion(marco))
def cabecera():
    q=F['cuerpos']['abside']['planta']
    # Segmentos según la DGC, en orden sur-norte.
    def altura(i):
        # Cota en la arista emitida, sin extrapolar el radio al recoger la vuelta.
        u,v=q[i]
        e,n,z=min(F['cuerpos']['abside']['malla']['puntos'],key=lambda t:(t[0]-O-u*ux-v*vx)**2+(t[1]-N-u*uy-v*vy)**2)
        return z
    # Cerco, modillones y teja de borde, con apertura en la vuelta del cilindro.
    for i in range(23,4,-1):
        a,b=q[i],q[i-1]
        w=paño(a,b)
        ea,eb=altura(i),altura(i-1);z=(ea+eb)*.5
        def canto(s,h):return [(s,d,h-y)for d,y in [(-.04,.046),(.266,.121),(.279,.212),(-.052,.171)]]
        M.prism(canto(-.034,ea),canto(w+.034,eb),teja,'Teja')
        if w>.263:
            M.plate([(-.031,ea-.17),(w+.031,eb-.17),(w+.031,eb-.282),(-.031,ea-.282)],-.045,.242,marco)
            for j in range(max(1,round(w/.213))):
                t=(j+.5)/max(1,round(w/.213));h=ea*(1-t)+eb*t
                D((t*w,-.016,h-.024),(t*w,.344,h-.115),.067,variacion(teja),'Teja',6,r2=.073)
            hilera(.023,w-.023,.0,z-.217,.611)
        if i>=17:
            ajedrez(0,w,.009,81.112)
    for i in [20,18]:
        u,v=q[i]
        M.map=en
        z=altura(i)-.164
        B(u-.232,u+.232,v-.232,v+.232,73.513,75.414,sil,mu)
        columna(u,v,75.318,z,.174,piedra)
        for h in [81.04,82.472]:
            balaustre(u,v,[(h-.179,.17),(h-.124,.226),(h+.052,.225),(h+.101,.244),(h+.137,.239)],marco,res=12)
            for j in range(9):
                a=tau*j/9
                t=u+.206*cos(a);r=v+.206*sin(a)
                D((t,r,h-.112),(t,r,h+.061),.037,sil,'Piedra',5,r2=.057)
    w=paño(q[20],q[18])
    # El arco ciego se apoya en una pared curva. Retranqueo del arco solo aparente.
    baqueton(w/2,.137,82.504,.709,.636,.052,piedra,n=26)
    for i in range(24):
        a=(i+.5)*pi/24
        x=w/2+.726*cos(a);z=82.504+.643*sin(a)
        D((x,.151,z),(x,.217,z),.032,marco,'Piedra',4,r2=.027)
    w=paño(q[18],q[16])
    x=w*.711
    columna(x-.744,.119,81.128,82.542,.099,piedra)
    dovelas(x,82.542,.672,.648,.313,.088,.148,piedra,15)
    for r in [.657,.98]:baqueton(x,.138,82.542,r,r-.039,.05,marco)
    w=paño(q[22],q[21])
    # Ventana de la cabecera entre los dos anexos modernos.
    x=w*.471
    B(x-.345,x+.345,-.027,.017,81.11,82.648,vidrio,'Cristal')
    for j in range(-1,2):B(x+.225*j-.018,x+.225*j+.018,.006,.062,81.085,82.657,hierro,'Metal')
    for j in range(5):B(x-.354,x+.354,.02,.061,81.197+.312*j,81.221+.312*j,hierro,'Metal')
    for sg in (-1,1):
        B(x+sg*.338,x+sg*.606,-.023,.211,81.067,82.764,sil,fina)
    M.plate([(x-.63,82.743),(x+.63,82.743),(x+.348,82.559),(x-.348,82.559)],-.018,.253,marco)
    w=paño(F['cuerpos']['este']['planta'][0],F['cuerpos']['este']['planta'][-2])
    cornisa(.014,w,.0,81.079,.106,ceniza)
    B(.014,w-.008,-.121,.079,69,76.789,ceniza,mu)
    B(-.013,w+.012,-.051,.174,76.742,76.845,ceniza)
    # Tendidos visibles, sin prolongarlos por tramos fuera de campo.
    M.map=en
    M.pipe([(25.794,2.14,81.793),(25.651,4.817,81.11),(25.615,5.911,81.168),
            (27.608,6.311,81.21),(29.491,7.277,81.139),(30.623,8.245,81.206),(30.646,8.387,82.119),
            (32.867,8.422,82.128),(35.168,8.403,82.205),(37.223,8.41,82.361)],.022,hierro,res=6)
    B(30.397,30.761,8.295,8.847,81.262,81.683,cal,'Metal')
    B(25.479,25.924,3.985,5.043,74.767,76.679,ceniza,'Metal')
    B(25.915,25.958,4.087,4.96,75.237,76.521,col('9da7a3'),'Metal')
    B(25.946,25.981,4.097,4.211,75.845,75.937,hierro,'Metal')
    # Papelera de la esquina de la capilla. El apoyo y su posición se estiman de la vista 22.
    D((26.029,1.416,74.489),(26.019,1.416,75.981),.041,ceniza)
    balaustre(26.19,1.41,[(75.308,.159),(75.361,.193),(75.923,.205),(76.016,.136)],
              col('929b99'),'Metal',10)
    B(26.11,26.269,1.206,1.263,75.879,75.957,hierro,'Metal')

def escalinata():
    M.map=en
    # Peldaños subdivididos en bloques. El seguimiento del pie se genera en campo.py.
    for i,(a,b,c,d) in enumerate(read(aqui/'Piezas.json')['lateral']):
        tint=col('cfbda5') if i==0 else col('9e917d')
        n=5 if i==0 else 6
        def punto(s,t,z):
            return tuple((1-s)*((1-t)*a[j]+t*d[j])+s*((1-t)*b[j]+t*c[j])+(z if j==2 else 0)for j in range(3))
        lecho=[a,b,c,d]
        M.prism([(x,y,z-.237)for x,y,z in lecho],[(x,y,z-.006)for x,y,z in lecho],scale(ceniza,.763))
        for j in range(n):
            t=(j+.004)/n;T=(j+.996)/n
            def p(z):return [punto(s,v,z)for s,v in [(0,t),(1,t),(1,T),(0,T)]]
            M.prism(p(-.263),p(0),variacion(tint,.794,1.047))
    # Murete que acompaña el borde meridional de la escalera. Termina a ras de patio.
    a,b,c,d=read(aqui/'Piezas.json')['lateral'][0]
    h=read(aqui/'Piezas.json')['lateral'][-1][1]
    M.plate([(a[0],74.282),(h[0]+.394,74.282),(h[0]+.394,74.812),(a[0],76.042)],-4.212,-4.052,ceniza,mu)
    # Retención de la rampa y murete bajo. El desnivel procede del plano
    # a cada lado. Los acabados y la sección de coronación son interpretados.
    eje=read(aqui/'Rampa.json')['muro']
    def segmento(A,Z,corona):
        x,y,h,b=A;u,v,k,e=Z
        w=paño((x,y),(u,v))
        # La trayectoria va hacia el sur. La coordenada de salida es el oeste.
        d=.144
        def extremo(t,hi,lo,rem):
            z=hi+rem
            return [(t,-d,lo-.168),(t,d+.026,lo-.168),(t,d+.026,z),(t,-d,z)]
        H,F=corona
        M.prism(extremo(-.005,h,b,H),extremo(w+.005,k,e,F),col('9d8b72'),mu)
        n=max(1,round(w/.686))
        def tapa(t,hi):
            return [(t,p,hi+z) for p,z in [(-.185,-.051),(.196,-.051),(.196,.055),(-.185,.055)]]
        for j in range(n):
            def punto(i):
                t=i/n
                return tapa(t*w,(h+H)*(1-t)+(k+F)*t)
            M.prism(punto(j+.005),punto(j+.995),variacion(ceniza,.81,1.08),fina)
    sup=[.042,.033,.036,.056,.442,.222,.081,.052,.04,.034,.056]
    for i,(a,b)in enumerate(zip(eje,eje[1:])):segmento(a,b,sup[i:i+2])
    w=paño((24.487,-4.18),(24.513,-8.367))
    M.plate([(0,74.564),(w,74.564),(w,75.929),(0,75.867)],-.166,.167,ceniza,mu)
    for i in range(6):
        x=i*w/6;y=x+w/6-.008
        M.plate([(x,75.85+x*.015),(y,75.85+y*.015),(y,75.932+y*.015),(x,75.932+x*.015)],-.183,.185,variacion(ceniza),fina)
    M.map=en
