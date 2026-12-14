"""Aplicación del control fotográfico de F0542/29. Cotas locales en metros.
La ubicación del vidrio y del montante es una interpretación de fondo a volumen cerrado.
No se añaden textos comerciales, accesos, escaleras ni mobiliario exento.
"""
from pathlib import Path
import math,random,json,hashlib
from mathutils import Vector
from taller import col,scale
from math import cos,sin,pi,sqrt
here=Path(__file__).parent.resolve()
def lateral(m,enrasada=False,terminaciones=False):
    informe=here/'Frente29.json'
    j=json.loads(informe.read_text(encoding='utf-8'))
    a=Vector((39.53,-28.32));b=Vector((47.35,-20.64))
    t=(b-a).normalized()
    n=Vector((t.y,-t.x))
    w=(b-a).length
    orig_map=m.map
    def plano(q,a=a,t=t,n=n):
        u,v,h=q
        return Vector((*(a+t*u+n*v),h))
    m.map=plano
    B=m.box
    K='Metal';C='Cristal';D='Madera'
    r=random.Random(54229)
    def tono(x,d=.045):return scale(x,r.uniform(1-d,1+d))
    caliza=col('c5ab8d')
    clara=col('ddc7a2')
    baja=col('bba183')
    oscura=col('997f66')
    cerco=col('956f4e')
    borde=col('614a3b')
    vidrio=col('35424a')
    forja=col('343439')
    # La pared prolonga la huella y tapa el encuentro inferior con el faldón.
    # El paño visto en 2025 es de mampostería clara bajo la hilada del alero.
    m.plate([(0,76.88),(w,76.88),(w,87.835),(0,87.779)],-.036,.033,col('dfc9aa'if enrasada else 'c5b29a'),'Mampostería clara' if enrasada else 'Mampostería')
    # Reborde de la hornacina. Las fotos no autorizan inferir pasos a su través.
    B(.009,w-.035,.027,.049,76.882,82.061,caliza)
    # Partes de la sillería visibles en zócalo de planta baja. Modulación gráfica.
    alturas=[76.90,77.56,77.99,78.39,78.86,79.18,79.52,79.88,80.25,80.58,80.86]
    for k,(h,H) in enumerate(zip(alturas,alturas[1:])):
        p=.022
        while w-p>.15:
            q=min(w-.043,p+r.uniform(.455,.747))
            if w-q<.21:q=w-.043
            if q-p>.016:
                B(p,q-.009,.041,.058,h,H-.009,tono(baja if k<6 else caliza,.088))
            p=q
    # Los dos pisos tienen tres ejes. Los huecos se cierran con vidrio opaco
    # y la sombra al interior de una jamba sobreelevada.
    ventanas=[]
    for piso,(Z,H,W) in enumerate(zip(j['ajuste_conjunto_z_m'],j['alturas_m_por_piso'],j['anchos_m_por_piso'])):
        for i,U in enumerate(j['ajuste_conjunto_u_m']):
            x,X=U-W/2,U+W/2
            y,Y=Z-H/2,Z+H/2
            dx=.225 if not piso else .179
            dz=.238 if not piso else .146
            B(x-dx,X+dx,.024,.094,y-dz,Y+dz,tono(clara))
            B(x-.023,X+.023,.088,.103,y-.027,Y+.024,col('705947'))
            B(x,X,.098,.107,y,Y,col('272626'),C)
            for e in (x,X-.041):
                B(e,e+.041,.104,.113,y+.01,Y-.014,tono(borde),D)
            B(x-dx-.011,X+dx+.011,.081,.159,y-.113,y-.057,tono(caliza))
            if not piso:
                B(x-dx+.004,X+dx-.004,.089,.111,Y+.012,Y+dz-.017,tono(clara,.064))
            # Barras individuales oscuras. El espaciado exacto y el número
            # no son medibles en estas copias de las fotografías.
            num=5 if not piso else 4
            for ai in range(num):
                u=x+.081+(X-x-.162)*ai/(num-1)
                m.cyl((u,.137,y-.045),(u,.137,Y+.009),.013,forja,K,6)
            m.cyl((x-.013,.132,y+.468),(X+.014,.132,y+.468),.011,forja,K,5)
            ventanas.append(dict(eje=i+1,piso=piso+1,hueco_u0_u1_z0_z1_m=[round(v,5)for v in [x,X,y,Y]]))
    # Aberturas a ras de las dos tiendas visibles en 2025. El dibujo de las
    # dos ventanas de exposición omite objetos y publicidad.
    puertas=[]
    for k,hueco in enumerate(('vidrio_I','acceso','vidrio_D')):
        (x,h1),(X,h0)=j['planta_baja_extremos_u_z_m'][hueco]
        # El borde inferior del panel central es visible, sin que pueda
        # determinarse la elevación de la planta del interior.
        borde_inferior=[78.536,78.475,78.956][k]
        B(x-.101,X+.102,.049,.105,77.954,h1+.148,tono(oscura))
        B(x,X,.102,.127,borde_inferior,h1,col('353331')if k==1 else vidrio,C)
        B(x-.008,x+.037,.118,.145,borde_inferior,h1,borde,D)
        B(X-.036,X+.009,.118,.145,borde_inferior,h1,borde,D)
        B(x+.027,X-.026,.117,.164,h1-.036,h1+.019,tono(borde),D)
        if k!=1:
            B(x-.04,X+.038,.121,.168,borde_inferior-.169,borde_inferior+.019,tono(caliza))
            B(x+.017,X-.021,.125,.158,h1-.259,h1-.224,borde,D)
            B(x+.041,x+.116,.128,.145,borde_inferior+.019,h1-.292,tono(cerco),D)
        else:
            B(x+.031,X-.034,.121,.146,borde_inferior,borde_inferior+.326,tono(cerco),D)
            B(x+.019,X-.021,.126,.152,80.536,80.583,tono(cerco),D)
            B(x+.062,x+.113,.141,.174,79.5,79.847,forja,K)
            B(x-.048,X+.048,.094,.198,78.205,borde_inferior,tono(clara))
        puertas.append(dict(rol=hueco,intervalo_m=[x,X,borde_inferior,h1]))
    # Arranques y dovelas de los dos arcos rebajados, con remate plano por
    # delante. En febrero de 2025 las dos lonas están casi recogidas.
    for i,(l,rp,z,altura,x,X) in enumerate([(2.814,6.53,80.994,.945,2.994,5.344),(7.493,10.453,81.164,.803,7.665,10.390)]):
        cx=(l+rp)*.5
        a0=(rp-l)*.5
        def arc(q,g):return (cx+(a0+g)*cos(q),z+(altura+g)*sin(q))
        relleno=[arc(k*pi/24,0)for k in range(25)]
        m.plate(relleno,.053,.092,tono(clara))
        for k in range(13):
            d,e=k*pi/13+.0018,(k+1)*pi/13-.0018
            m.plate([arc(d,-.006),arc(e,-.006),arc(e,.177),arc(d,.177)],.053,.114,tono(baja,.115))
        B(l-.133,rp+.129,.101,.153,z-.067,z+.056,tono(clara))
        # La lona plegada se representa opaca. No se animan posiciones de otros años.
        m.cyl((x-.083,.171,z-.03),(X+.083,.171,z-.03),.045,forja,K,8)
        m.prism([(x,.154,z-.077),(X,.154,z-.077),(X,.409,z-.245),(x,.409,z-.245)],
                [(x,.154,z-.032),(X,.154,z-.032),(X,.409,z-.20),(x,.409,z-.20)],col('e8d6b7'),'Teja')
        for k in range(11):
            a=x+(X-x)*k/11;d=x+(X-x)*(k+1)/11
            m.plate([(a,z-.208),(d,z-.208),(d,z-.256),((a+d)*.5,z-.301),(a,z-.256)],.385,.405,tono(col('e5d2af')))
        for u in [x+.019,X-.019]:
            m.cyl((u,.139,z-.339),(u,.397,z-.248),.014,forja,K,6)
    # Par de cajas opacas y placa en el encuentro con el frente de 0540.
    # Se conservan las dimensiones aparentes sin texto ni identificación comercial.
    cajas=[]
    for i,elem in enumerate(j['cajas']):
        pair=[elem[k]for k in ['regidor','castillo']]
        z=sum(a['centro_u_z_m'][1] for a in pair)*.5
        alto=sum(a['alto_m']for a in pair)*.5
        ancho=sum(a['ancho_m']for a in pair)*.5
        x=[10.635,10.540,10.629][i]
        fondo=[.288,.199,.135][i]
        m.box(x-ancho*.5,x+ancho*.5,.032,fondo,z-alto*.5,z+alto*.5,col(['b9bac1','a19e93','b09b7d'][i]),K)
        m.box(x-ancho*.5+.011,x+ancho*.5-.011,fondo-.005,fondo+.013,z-alto*.5+.009,z+alto*.5-.008,col(['dadce0','cac9c1','e7d8c6'][i]),K)
        cajas.append(dict(categoria=elem['lectura'],x=x,z=round(z,4),ancho=round(ancho,4),alto=round(alto,4),fondo_max=fondo+.013))
    # Se reconoce el recorrido hacia ambas bajantes. La fijación queda oculta.
    # En la prueba G los cuatro extremos vuelven al muro junto a cada tubo.
    cables=[]
    def cable(centros,r,color,tag,res):
        a=Vector((39.53,-28.32));t=(Vector((47.35,-20.64))-a).normalized();n=Vector((t.y,-t.x))
        m.pipe(centros,r,color,tag,res)
        if not terminaciones:return
        # Plano de /30, traza del apéndice de Encuentro desde la esquina de la cárcel.
        ant=Vector((33.98,-32.56));t30=(a-ant).normalized();n30=Vector((t30.y,-t30.x))
        pt=ant+6.407*t30+.025*n30
        izq=((pt-a).dot(t),(pt-a).dot(n))
        # La distancia al eje de cada tubo es mayor que la suma de radios.
        for borde,q,xy in [('30',centros[0],izq),('29',centros[-1],(10.918,.010))]:
            h=q[2]
            # Solape de 4 mm en la unión para que la curva sea continua.
            ini=(*q[:1],q[1]+.004,h)
            fin=(*xy,h)
            m.cyl(ini,fin,r,color,tag,res)
            cables.append(dict(frente=borde,inicio_uvz_m=ini,fin_uvz_m=fin,radio_m=r,lados=res))
    cable([(-.568,.21,86.875),(.34,.178,86.658),(2.972,.212,86.029),(5.586,.213,85.652),(7.09,.206,85.524),(9.77,.242,85.439),(10.913,.213,85.457)],.0155,forja,K,6)
    cable([(-.573,.208,82.213),(.578,.207,82.175),(3.255,.147,82.514),(4.36,.213,82.437),(6.84,.184,82.255),(8.918,.203,82.237),(10.872,.152,82.339)],.009,forja,K,5)
    m.map=orig_map
    return dict(**({'extremos_cable_ensayo':cables} if terminaciones else {}),frente='F0542-00-029',ajuste_sha256=hashlib.sha256(informe.read_bytes()).hexdigest(),
                ventanas=ventanas,paños_inferiores=puertas,servicios=cajas,
                origen='Eje de F0542-00-029 en sentido inverso al anillo. U de 0 en la esquina junto al reloj de sol hasta la Casa del Regidor.',
                limites='Sin mediciones en calle. Se mantienen los huecos ya interpretados con posición revisada. Despiece indicativo. Fondo de tiendas, detalles de cámaras, objetos del escaparate y rótulos omitidos. Telas replegadas según la vista de febrero de 2025.')
