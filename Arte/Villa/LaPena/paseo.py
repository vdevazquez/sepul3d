"""Baranda, jardín y alumbrado desde Campo de la Virgen. Lecturas en Jardin.json.
Las copas de árboles se incorporan en el conjunto a partir del LiDAR.
"""
from taller_pena import *
datos=read(aqui/'Jardin.json')['objetos']
def baranda():
    M.map=en
    madera=col('68553c')
    postes=datos['baranda']['posicion']
    for i,(x,y,z)in enumerate(postes):
        base=z-.308
        altura=z+[.91,.866,1.016,.93,.934,.97][i]
        B(x-.181,x+.181,y-.181,y+.181,base,altura-.037,scale(ceniza,.763),fina)
        # Revestimiento irregular de los pilares, con cara al paseo.
        for n in range(5):
            a=z-.038+n*.194
            X=x+M.r.uniform(-.041,.041)
            for x0,x1 in [(x-.207,X),(X+.007,x+.205)]:
                t=variacion(piedra,.568,.97)
                g=M.r.uniform(-.021,.021)
                for d in [-1,1]:
                    M.plate([(x0+.015,a),(x1-.016,a+.011),(x1,a+.16),(x0,a+.181)],
                               y+d*.169,y+d*(.204+g),t)
            B(x-.218,x-.167,y-.189,y+.181,a,a+.176,t)
            B(x+.172,x+.211,y-.189,y+.178,a,a+.176,variacion(ceniza))
        B(x-.219,x+.211,y-.217,y+.214,altura-.077,altura+.018,ceniza)
    for a,b in zip(postes,postes[1:]):
        for h in [.269,.787]:
            p=Vector(a);q=Vector(b);p.z+=h;q.z+=h
            t=p.lerp(q,.51);t.z-=.026
            M.pipe([p,t,q],.041,variacion(madera),'Madera',8)
def arbusto(P,h):
    color=col('606425')
    for A,Z in zip(P,P[1:]):
        w=paño(A[:2],Z[:2])
        dz=Z[2]-A[2]
        n=round(w/.136)
        def altura(i):return A[2]+i/n*dz
        def perfil(i):
            t=i*w/n
            u=M.r.uniform(.196,.238)
            H=altura(i)+h+M.r.uniform(-.043,.038)
            return [(t,d,z)for d,z in [(-.156,altura(i)-.179),(-u,H-.183),(-.17,H-.016),(.025,H),(.194,H-.023),(u,H-.157),(.152,altura(i)-.18)]]
        curva([perfil(i)for i in range(n+1)],color,'Seto')
        for i in range(n):
            t=(i+.5)*w/n;z=altura(i)
            for d in [-.212,.0,.216]:
                h0=z+h+M.r.uniform(-.012,.03)
                if d:h0-=M.r.uniform(.096,.391)
                # Volumen irregular y brotes cortos. No se asigna especie.
                D((t-.05,d*.826,h0-.074),(t+.026,d*1.08,h0+.031),.09,
                  variacion(color,.55,1.63),'Seto',4,r2=.043)
def poste(x,y,z):
    tono=col('292a27')
    balaustre(x,y,[(z-.195,.124),(z+.167,.163),(z+.211,.144),(z+.244,.14),
        (z+.29,.111),(z+.673,.095),(z+.704,.137),(z+.78,.148),(z+.812,.102),
        (z+.844,.116),(z+.882,.113),(z+.931,.071),(z+3.312,.048),
        (z+3.362,.114),(z+3.391,.163)],tono,'Metal',10)
    Z=z+3.386
    def base(h,l):return [(x+a*l,y+b*l,Z+h)for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    a=base(0,.122);b=base(.439,.192)
    M.prism(a,b,col('c5c6b6'),'Cristal')
    for A,C in zip(a,b):D(A,C,.018,tono,res=5)
    M.prism(base(.426,.226),base(.471,.244),tono,'Metal')
    M.prism(base(.467,.244),base(.677,.048),tono,'Metal')
    M.sphere((x,y,Z+.723),.069,tono,'Metal',8,4)
def mobiliario():
    baranda()
    arbusto(datos['seto']['posicion'],.612)
    arbusto(datos['seto_largo']['posicion'],.534)
    M.map=en
    for k in ['farola_oeste','farola_este']:poste(*datos[k]['posicion'][0])
    x,y,z=datos['papelera']['posicion'][0]
    D((x,y,z-.19),(x,y,z+.387),.058,hierro)
    balaustre(x,y,[(z+.337,.165),(z+.41,.187),(z+.981,.212),(z+.989,.224),(z+1.05,.222)],col('4a5251'),'Metal',10)
    D((x,y,z+1.014),(x,y,z+1.056),.188,hierro,'Metal',10)
    x,y,z=datos['atril']['posicion'][0]
    B(x-.276,x+.276,y-.116,y+.193,z-.191,z+.837,ceniza,fina)
    a=[(y-.227,z+.794),(y+.19,z+.956),(y+.204,z+.867),(y-.23,z+.706)]
    M.prism([(x-.31,v,h)for v,h in a],[(x+.31,v,h)for v,h in a],col('644939'),'Metal')
    a=[(y-.196,z+.789),(y+.157,z+.944),(y+.159,z+.958),(y-.197,z+.812)]
    M.prism([(x-.28,v,h)for v,h in a],[(x+.28,v,h)for v,h in a],col('a59f91'),'Metal')
    p,q=datos['panel']['posicion']
    w=paño(p[:2],q[:2])
    madera=col('986a43')
    for x,z in [(0,p[2]),(w,q[2])]:D((x,0,z-.243),(x,0,z+2.831),.067,madera,'Madera',9)
    z=(p[2]+q[2])*.5
    for h in [z+2.026,z+2.691]:
        D((.0,-.074,h),(w,-.074,h),.066,madera,'Madera',9)
        for t in [.078,w-.073]:D((t,-.036,h),(t,-.146,h),.015,ceniza,'Metal',6)
    for i in range(3):
        x=.131+i*(w-.262)/3
        B(x,x+(w-.262)/3-.012,-.142,-.11,z+1.967,z+2.753,variacion(nogal,.61,1.108),'Madera')

