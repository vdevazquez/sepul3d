"""Cárcel, T02. Lecturas de dos fotografías sin incrustarlas en el material.
python medir_t02.py [--foto 4000x3000.jpg] [--salida directorio]
El cotejo fotométrico opcional necesita la referencia CC BY-SA 4.0 de 2016.
"""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
from scipy.optimize import least_squares,brentq
from scipy.spatial.transform import Rotation
from scipy.ndimage import uniform_filter
from scipy.stats import binned_statistic
from PIL import Image
from shapely.geometry import Polygon,Point,LineString
from shapely import contains_xy
D=Path(__file__).resolve().parent
P=D.parents[2]
sys.path.insert(0,str(D.parent/'Alfonso'))
from base import suelo,leer,guardar,res,r
edif=leer(P/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
firme=next(o for o in leer(P/'Arte/Geometria/firmes.json')if o['id']=='T02')
control=leer(P/'Arte/Geometria/control_carcel.json')
calle=np.array(control['control_xy_por_indice'])
A=calle[0];T=calle[2]-A;T/=np.linalg.norm(T);N=T[[1,0]]*[1,-1]
def xy(uv):return A+np.array(uv)@np.array([T,N])
def uv(en):return (np.array(en)[...,:2]-A)@np.column_stack([T,N])
def base(uv,h=0):
    p=xy(uv)
    return np.c_[p,suelo(*p.T)+h]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dispersión(x):
    return {'n':len(x),'min_med_p90_max':res(np.percentile(x,[0,50,90,100]))}
contorno=uv(firme['puntos'])
assert np.allclose(contorno[2],[0.,0.]) and np.allclose(contorno[0],[16.3496453,0.],atol=.002)
borde=contorno[4:11]
def franja(u):
    # Progresiva y separación hasta el segmento más cercano. El extremo se prolonga.
    dr=np.diff(borde,axis=0)
    L=np.linalg.norm(dr,axis=1)
    t=dr/L[:,None];n=t[:,[1,0]]*[1,-1]
    mejor=np.full(len(u),np.inf)
    s=np.zeros(len(u));d=np.zeros(len(u))
    for j in range(len(t)):
        p=u-borde[j]
        h,k=p@t[j],p@n[j]
        g=(h-np.clip(h,0,L[j]))**2+k**2
        si=g<mejor
        s[si]=L[:j].sum()+h[si];d[si]=k[si];mejor[si]=g[si]
    return s,d

# Benjamín Núñez González, 02/07/2016. Original de 4000 × 3000 px.
huella16='66ff34cfe94dd6fa03d37ca0a9c0c3b97aa6c52b4c7e4793c3828e5419c412a9'
# Cruce de la línea de contacto con la calzada. Se apartan cortes confundibles con sombras.
Y=np.asarray([2986,2980,2973,2968,2962,2956,2950,2944,2937,2931,2924,2919,2912,2906,
              2898,2892,2885,2878,2870,0,2854,2850,2841,2834,2827,2820,2813,2803,2796,0,
              2778,2770,2761,0,0,2733,2725,0,2705,2696,2687,2675,2665,2654,2643,2631,
              2620,2608,2596,2584,2570,2559,2547,2532])
X=750+np.arange(len(Y))*50
X,Y=X[Y>0],Y[Y>0]
Fac=np.array(control['control_camara_xyz']);Pix=np.array(control['observacion_px'])*3.125
B=np.vstack([np.linspace(u,v,40,endpoint=False)for u,v in zip(borde,borde[1:])])
S=base(B)
Q=np.r_[control['variantes'][1]['pose'],control['variantes'][1]['focal_px']*3.125,0.]
def rot16(q):return Rotation.from_euler('ZYX',[q[3],q[5],q[4]]).as_matrix()
def ver16(q,pts):
    x,y,z=((np.array(pts)-q[:3])@rot16(q)).T
    l=q[6]*(1.+q[7]*(x*x+z*z)/(y*y))/y
    return np.array([x*l+2000,1500-z*l]).T
def db(q,s=S):
    r=ver16(q,s)
    if not np.all(np.diff(r[:,0])>0):
        return np.full_like(X,1000.,dtype=float)
    return np.interp(X,r[:,0],r[:,1])-Y
def fit16(k=True,focal=None,traslado=0.,altura=0.,guardar_grupo=-1):
    s=base(B+[0,traslado],altura)
    mascara=np.arange(len(X))//7!=guardar_grupo
    def err(q):
        e=ver16(q,Fac)-Pix
        e[:5,1]*=.56;e[[1,6],0]*=.33
        f=(q[6]-Q[6])/(Q[6]*.035) if focal is None else 0
        return np.r_[(e/20).ravel(),f,q[7]/(.035 if k else .00001),db(q,s)[mascara]/10]
    if focal is None:
        z=least_squares(err,Q,loss='soft_l1')
        w=z.x
    else:
        def pack(p):return np.r_[p[:6],Q[6]*focal,p[6]]
        z=least_squares(lambda p:err(pack(p)),np.r_[Q[:6],0.],loss='soft_l1')
        w=pack(z.x)
    assert z.success and np.all(np.diff(ver16(w,s)[:,0])>0)
    assert np.median(np.linalg.norm(ver16(w,Fac)-Pix,axis=1))<65
    return w
def ray16(q,x,y,h=0):
    a,b=(x-2000)/q[6],(1500-y)/q[6]
    k=1
    for _ in range(6):k=1+q[7]*(a*a+b*b)/k**2
    t=rot16(q)@[a/k,1,b/k]
    p=brentq(lambda p:q[2]+p*t[2]-h-suelo(*(q[:2]+p*t[:2])),.02,36)
    return uv(q[:2]+p*t[:2])
def resumen16(q):
    return dict(pose=q.tolist(),marcas_px=dispersión(np.linalg.norm(ver16(q,Fac)-Pix,axis=1)),borde_px=dispersión(abs(db(q))))
macetas=[[1018,2828],[1900,2735],[2540,2643],[2950,2566],[3196,2510]]
def lectura16(q):
    ensayos=[fit16(k=False),fit16(focal=.95),fit16(focal=1.05),fit16(traslado=.12),fit16(traslado=-.12),fit16(altura=.04),fit16(altura=-.04)]
    grupos=[]
    for i in range(7):
        m=np.arange(len(X))//7==i
        grupos.extend(abs(db(fit16(guardar_grupo=i)))[m])
    def pies(p):return [ray16(p,*h)for h in macetas]
    m=np.array(pies(q))
    z=np.array([pies(p)for p in ensayos])
    return dict(foto='Vieja cárcel de Sepúlveda, Segovia, España, 2016 33. Benjamín Núñez González, 02/07/2016, CC BY-SA 4.0. Ver Fotografias.csv.',
        sha256=huella16,tamano_px=[4000,3000],orden='E, N, H locales, acimut, elevación y giro en radianes, focal en px, k radial.',
        controles='Geometria/control_carcel.json. Once marcas de fachada llevadas a 4000 px. Mismo suelo2025 y contorno T02.',
        borde_xy_px=np.c_[X,Y].tolist(),base=resumen16(Q),ensayo=resumen16(q),
        variantes=dict(zip(['sin_radial','focal_095','focal_105','dv_012','dv_menos012','dZ_004','dZ_menos004'],[resumen16(p)for p in ensayos])),
        borde_reservado_px=dispersión(grupos),
        jardineras=dict(pie_aparente_px=macetas,pie_uv_m=res(m),pie_xy_m=res(xy(m)),
            dispersion_max_por_pie_m=res(np.max(np.linalg.norm(z-m,axis=2),axis=0)),
            separacion_del_borde_m=res([LineString(borde).distance(Point(p))for p in m]),
            estado='Muebles de 2016. El borde mejora la orientación en planta sin fijar posiciones de 2026.'))
# El Pregonero de Sepúlveda, artículo 11235, publicado el 03/09/2026, 600 × 450 px.
# Solo coordenadas del edificio y firme. No se incluyen muestras de imagen en el modelo.
huella26='0578f89a7850f9cf7bb28c625ed6e310b694a3bd49d3b326edecfa04d8f945b4'
ejes=leer(P/'Arte/Trigo/Firme/Losas.json')
origen,ax,ay=(np.array(ejes[n])for n in ['A','T','N'])
anclas={o['nombre']:o for o in leer(D.parent/'Optica551/Marcas.json')}
bajo=[(195,222,220,222),(251,222,277,222),(310,222,351,222),(388,222,416,222),(453,223,483,223)]
alto=[(195,135,220,135),(252,134,277,134),(315,132,349,132),(388,131,416,131),(454,129,483,129)]
marcas={}
for j,L in enumerate([bajo,alto]):
    for i,(l,h,b,z)in enumerate(L):
        marcas[f'V{j}{i+1}_IT']=(l,h);marcas[f'V{j}{i+1}_DT']=(b,z)
marcas.update(centro_extremo_I=(158,108),centro_extremo_D=(521,100),codo_bajo_I=(165,206),codo_bajo_D=(513,204))
anclas3=np.array([anclas[k]['sdz_m']for k in marcas]);anclas2=np.array(list(marcas.values()))
def en(s,d):return origen+ax*s+ay*d
def rot26(q):return Rotation.from_euler('yxz',q[3:6]).as_matrix()
def ver26(q):
    x=anclas3-q[:3]
    m=np.column_stack([x[:,0],x[:,2],-x[:,1]])@rot26(q).T
    return m[:,:2]/m[:,2:]*[q[6],-q[6]]+[300,225]
def ray26(q,x,y):
    a,b,c=np.array([(x-300)/q[6],(225-y)/q[6],1])@rot26(q)
    def p(t):return en(q[0]+a*t,q[1]-c*t)
    return uv(p(brentq(lambda t:q[2]+b*t-suelo(*p(t)),0,q[1]*1.1)))
def fit26(f,h):
    def pack(z):
        s,d=z[:2]
        return np.r_[s,d,suelo(*en(s,d))+h,z[2:],f]
    p=least_squares(lambda z:(ver26(pack(z))-anclas2).ravel(),[8.,f/24.4,.125,0.,0.],loss='soft_l1',f_scale=1.5)
    return pack(p.x)
extremos=np.array([[68,434],[94,435],[123,436],[142,436],[298,439],[321,441],[353,442],[451,445],[516,447]])
cruces=np.array([[152,436],[279,439],[517,446]])
jard26=np.array([[175,363],[398,381]])
def lectura26():
    datos=[]
    for f in (385,410,429,436,460):
        for h in (1.55,1.9,2.16):
            q=fit26(f,h);ojo=Point(en(*q[:2]))
            pie=np.array([ray26(q,*p)for p in jard26])
            dist=franja(pie)[1];limite=Polygon(edif[542][1][0]).distance(ojo)
            M=np.array([ray26(q,*p)for p in extremos])
            J=np.array([ray26(q,*p)for p in cruces])
            p=np.polyfit(M[:,0],M[:,1],1)
            datos.append(dict(f_px=f,altura_m=h,pose=q.tolist(),control_px=dispersión(np.linalg.norm(ver26(q)-anclas2,axis=1)),
                libre_m=r(limite),jardineras_uv_m=res(pie),despeje_m=res(dist),cruces_uv_m=res(J),
                angulo_grados=r(np.degrees(np.arctan(p[0]))),vano_m=res(np.linalg.norm(np.diff(J,axis=0),axis=1)),
                usar=bool(limite>.19 and min(dist)>.46 and max(dist)<2.35)))
    admitidos=[o for o in datos if o['usar']]
    assert len(admitidos)>2
    ancho,largo=np.array([o['vano_m'] for o in admitidos]).T
    return dict(foto='El Pregonero de Sepúlveda · Asociación Cultural Arco de la Villa · 11235, 03/09/2026, fecha de cámara no certificada.',
        sha256=huella26,tamano_px=[600,450],orden='s,d,Z de la Casa Consistorial, rotación yxz en radianes, focal en px.',
        controles_px=marcas,línea_px=extremos.tolist(),cruces_px=cruces.tolist(),jardineras_px=jard26.tolist(),
        filtro='Centro de toma a más de 19 cm del edificio 0542. Distancia de los dos pies aparentes al borde entre 46 cm y 2,35 m. Filtro amplio de posición, sin presuponer la de 2016.',
        candidatos=datos,admitidos=len(admitidos),angulo_grados=dispersión([o['angulo_grados']for o in admitidos]),
        franja_m=dispersión(ancho),panel_m=dispersión(largo),modulo_m=dispersión(ancho+largo))

def respuesta16(foto,q):
    # Contraste de luminosidad. Los píxeles originales se leen en memoria y no se escriben.
    from scipy.ndimage import gaussian_filter1d,minimum_filter1d
    from scipy.signal import find_peaks
    assert sha(foto)==huella16,'Se requiere el original de la referencia de 2016'
    with Image.open(foto)as im:
        assert im.size==(4000,3000)
        rgb=np.asarray(im)[2200:,:,:].astype(np.float32)
    l=rgb.mean(2)
    c=rgb[:,:,0]-rgb[:,:,2]
    gris=uniform_filter(l,7)
    sigma=np.sqrt(np.maximum(uniform_filter(l*l,7)-gris*gris,0.))
    u,v=np.meshgrid(np.arange(-1,18,.02),np.arange(.1,9.3,.02))
    plano=np.c_[u.ravel(),v.ravel()]
    pr=ver16(q,base(plano))
    x0,y0=np.rint(pr).astype(int).T
    m=(x0>2)&(x0<3997)&(y0>2202)&(y0<2997)&contains_xy(Polygon(contorno),*plano.T)
    ix,iy=x0[m],y0[m]-2200
    p=plano[m];x,y=pr[m].T
    L,S,C=gris[iy,ix],sigma[iy,ix],c[iy,ix]
    # Ventanas de sombra y sol. Se dejan fuera saturaciones, oclusiones y manchas del cambio de luz.
    h=(((L>42)&(L<122)&(C<4))|((L>188)&(C>-10)))&(C>-39)&(C<42)&(S<18)
    for x0,x1,y1 in [(0,292,2795),(785,1280,2875),(1370,1710,2570),(1710,2130,2760),
                     (2140,2380,2480),(2390,2695,2675),(2840,3060,2600),(3120,3270,2545),(3370,4000,2480)]:
        h&=~((x>x0)&(x<x1)&(y<y1))
    h&=~((x>3200)&(y>2630))
    u,v=p[h].T
    x,L,S,C=x[h],L[h],S[h],C[h]
    s,d=franja(p[h])
    r0=np.clip(S/(1.15+L/80),.25,4)
    r1=(u>1)&(u<16.45)&(v>.27)
    # Ancho de la franja. Un único salto busca el mínimo error absoluto en medianas por intervalo.
    z=binned_statistic(d[r1],r0[r1],'median',bins=np.arange(0,3.501,.1))[0]
    def salto(i):
        return sum(abs(w-np.median(w)).sum()for w in (z[:i],z[i:]))
    i=min(range(4,31),key=salto)
    mascara=(s>.05)&(s<16.75)&(d>0)&(d<1.6)&(L>178)&(x>400)&(x<3370)&(S<12)&(C>3)&(C<40)
    def picos(k):
        a,b=k*.28+.08,k*.28+.35
        t=mascara&(d>a)&(d<b)
        z=np.arange(0,15,.04)
        n=np.histogram(s[t],bins=z)[0]
        rn=np.histogram(s[t],bins=z,weights=L[t].astype(float))[0]/np.maximum(n,1)
        p=find_peaks(rn-gaussian_filter1d(rn,2),distance=10,height=1.8)[0]
        p=p[minimum_filter1d(n,9)[p]>3]
        return dict(ventana_m=res([a,b]),picos_m=res(z[p]+.02))
    picos_s=[picos(k)for k in range(5)]
    # Cada máximo se confirma si tiene compañero en otra ventana independiente a menos de 11 cm.
    lista=sorted((s,k)for k,m in enumerate(picos_s)for s in m['picos_m'])
    grupos=[]
    for s1,k in lista:
        if not grupos or s1-grupos[-1][0][0]>.11:grupos.append([])
        grupos[-1].append((s1,k))
    doble=np.array([np.median([s for s,k in g])for g in grupos if len(set(k for s,k in g))>=2])
    t=doble[(doble>.4)&(doble<8.5)]
    # Ensayo de paños interiores; el ajuste de posición parte del ángulo y del ancho vistos en 2026.
    def prueba(angulo,paso,franja,centroU,centroV):
        a=np.radians(angulo)
        X=u*np.cos(a)+v*np.sin(a);Y=-u*np.sin(a)+v*np.cos(a)
        def cerca(x,origen):
            return abs((x-origen+paso*.5)%paso-paso*.5)<franja/2
        liso=cerca(X,centroU)|cerca(Y,centroV)
        t=(d>2.05)&(v>.48)&(u>1)&(u<16.35)
        return dict(giro=angulo,paso_m=paso,lisa=dispersión(r0[t&liso]),árido=dispersión(r0[t&~liso]))
    return dict(sha256=huella16,
        lectura='Luminosidad media sRGB. Desviación local 7 × 7 px dividida por 1,15 + media/80. Muestreo en planta cada 2 cm. Dependencia espacial, recorte de sombras y oclusiones.',
        muestras=len(u),perfil_desde_calzada_10cm=res(z),transicion_m=r(.1*i),
        medianas_antes_despues=res([np.median(z[:i]),np.median(z[i:])]),
        ventanas=picos_s,limite_picos='Máximos positivos de luminosidad por intervalos de 4 cm. Asociación entre ventanas distintas a menos de 11 cm.',
        juntas_compartidas_m=res(doble),diferencias_entre_04_y_85_m=res(np.diff(t)),
        ensayo_interior=prueba(2.8,3.55,1.20,14.04,3.65))

def generar(salida,foto):
    salida.mkdir(exist_ok=True,parents=True)
    q=fit16()
    camara=dict(criterio='Ensayo de posición y escala. Las marcas no son una ortorrectificación ni un levantamiento de precisión.',
        referencia='ETRS89 / UTM 30N. Origen local (437250, 4572050, 900) m. u sigue el frente de la Cárcel. v sale hacia la plaza.',
        A=A.tolist(),T=T.tolist(),N=N.tolist(),area_m2=r(Polygon(contorno).area),contorno_uv_m=res(contorno),
        suelo=sha(P/'Arte/Nube/suelo2025.json'),control_cárcel=sha(P/'Arte/Geometria/control_carcel.json'),
        marcas_ayuntamiento=sha(D.parent/'Optica551/Marcas.json'),frente=lectura16(q),opuesta=lectura26())
    if foto is not None:
        bandas=respuesta16(foto,q)
        guardar(salida/'Bandas2016.json',bandas)
    else:
        bandas=leer(D/'Bandas2016.json')
        assert bandas['sha256']==huella16
    guardar(salida/'Mediciones.json',camara)
    print('Medianas píxel, ajuste y siete reservas',camara['frente']['ensayo']['borde_px'],camara['frente']['borde_reservado_px'])
    print('Lectura opuesta',camara['opuesta']['admitidos'],camara['opuesta']['modulo_m'])
    print('Cenefa',bandas['transicion_m'],bandas['juntas_compartidas_m'],bandas['diferencias_entre_04_y_85_m'])
    print('Paños',bandas['ensayo_interior'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--foto',type=Path)
    p.add_argument('--salida',type=Path,default=D)
    g=p.parse_args()
    generar(g.salida,g.foto)
