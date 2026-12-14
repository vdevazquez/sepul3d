"""Galería, coro alto, nave y capilla. El ámbito del pórtico se lee desde fuera.
El aparejo y las piezas secundarias se generan a partir de las proporciones vistas."""
from taller_pena import *
def coro():
    # Ala oeste, con planta baja abierta bajo el cuerpo alto de la balconada.
    M.map=en
    M.prism([(x,y,69.012)for x,y in [(-5.578,.593),(-3.066,.593),(-3.066,5.093),(-.608,5.093),(-.41,18.384),(-5.512,18.059)]],
          [(x,y,84.488)for x,y in [(-5.578,.593),(-3.066,.593),(-3.066,5.093),(-.608,5.093),(-.41,18.384),(-5.512,18.059)]],piedra,mu)
    B(-5.563,.063,.533,5.118,81.224,81.562,piedra,mu)
    B(-5.573,-4.558,-.018,5.009,81.234,84.432,piedra,fina)
    B(-.882,.03,-.014,5.011,81.237,84.393,piedra,fina)
    B(-4.561,-.877,1.98,5.014,81.39,84.405,piedra,fina)
    frente()
    pared('coro',-1.159,-1.47,cal,'Revoco')
    B(-5.582,.012,-.85,.004,81.006,81.41,piedra,fina)
    B(-5.59,.07,-.009,.129,81.302,81.479,piedra,fina)
    B(-4.59,-.832,-1.206,.683,81.41,81.587,sil)
    B(-4.673,-.756,-.207,.715,81.431,81.502,marco)
    B(-4.638,-.781,-.082,.728,81.498,81.583,marco)
    x=-2.717
    B(x-.755,x+.755,-1.786,-1.47,81.521,83.669,nogal,'Madera')
    for sgn in [-1,1]:
        a=x+.329*sgn
        B(a-.264,a+.264,-1.466,-1.437,82.359,83.486,vidrio,'Cristal')
        B(a-.264,a+.264,-1.463,-1.423,81.729,82.245,sombra,'Madera')
        B(a-.221,a+.221,-1.429,-1.419,81.798,82.19,pino,'Madera')
        for z in [82.618,83.226]:B(a-.269,a+.269,-1.444,-1.402,z,z+.034,nogal,'Madera')
    for x in [-5.059,-.423]:cornisa(x-.499,x+.499,.01,84.098,.126)
    for i in range(10):
        x=-4.527+i*.399
        B(x-.062,x+.062,-1.34,.096,84.101,84.434,nogal,'Madera')
    B(-4.591,-.832,-1.28,-1.147,84.117,84.346,pino,'Madera')
    # Barandilla en tres tramos, con rombos bajos y montantes de hierro.
    for a,b in [((-4.594,-.629),(-.845,-.629)),((-.845,-.629),(-.845,.084)),((-4.594,.084),(-4.594,-.629))]:
        w=paño(a,b)
        n=round(w/.14)
        for z,r in [(81.622,.021),(81.756,.015),(82.59,.026)]:D((-.03,0,z),(w+.03,0,z),r,hierro,res=6)
        for i in range(n+1):
            t=w*i/n
            D((t,0,81.561),(t,0,82.593),.018 if not i or i==n else .01,hierro,res=5)
            if i==n:continue
            for z,h in [(81.635,81.754),(81.754,81.635)]:
                D((t,.004,z),(t+w/n,.004,h),.0075,hierro,res=4)
def rejas():
    frente()
    pared('galeria',.0,-.644,piedra,fina)
    pared('gemelos',.0,-.64,piedra,fina)
    for k in ['galeria','gemelos']:
        m=P['muros'][k]
        a,b=m['extremos'][:2]
        fino=k=='gemelos'
        cornisa(a,b,-.011,80.887 if fino else 80.999,.129,ceniza)
        B(a,b,-.858,.003,69.116,77.147,sil,mu)
        for x,r,p,z,h,n in m['huecos']:
            dovelas(x,z,r-.003,h-.003,.154 if fino else .202,-.054,.024,marco,13 if fino else 23)
            B(x-r-.074,x+r+.074,-.65,.041,p-.102,p+.019,cal)
            for signo in [-1,1]:
                a=x+(r+.052)*signo
                dintel(a,0,z+.025,.113,.09)
                dintel(a,-.008,z-.093,.075,.061)
            if fino:
                baqueton(x,.034,z,r+.119,h+.116,.037,marco,res=5)
                for sg in (-1,1):columna(x+(r+.094)*sg,.006,p,z,.087,piedra,True)
            nf=7 if fino else 19
            for i in range(nf):
                t=(i+1)*2/(nf+1)-1
                a=x+r*t
                B(a-.019,a+.019,-.272,-.226,p-.017,z+h*sqrt(1-t*t)+.023,variacion(forja,.772,1.032),'Metal')
            B(x-r-.026,x+r+.026,-.267,-.19,z-.057,z+.012,forja,'Metal')
            B(x-r-.016,x+r+.016,-.275,-.219,78.594,78.627,forja,'Metal')
    # Rodapié, bancada de piedra y losas del suelo interior.
    for a,b in [(-5.63,7.166),(13.51,16.51)]:
        B(a,b,-.139,.192,75.44,76.837,ceniza,mu)
        B(a,b,-.451,.217,76.786,76.884,marco)
        B(a,b,-1.46,-.651,76.948,77.319,sil,fina)
        B(a,b,-1.465,-.651,77.312,77.381,marco)
        B(a,b,-.954,-.565,77.335,77.58,piedra,fina)
    B(-3.21,16.507,-5.188,-1.243,69.233,77.037,ceniza,mu)
    B(-3.21,7.503,-1.29,-.56,69.233,77.033,ceniza,mu)
    B(13.347,16.507,-1.29,-.56,69.233,77.034,ceniza,mu)
    # Juntas transversales observadas en losas. Sin patrón de planta inventado en la plaza.
    for i in range(10):
        d=-1.283-i*.395
        B(-3.04,16.433,d-.009,d+.009,77.031,77.041,scale(ceniza,.5))
    # Vigas y entablado al pie del coro alto.
    B(-3.147,.111,-5.107,-.628,80.963,81.375,nogal,'Madera')
    for i in range(9):B(-3.153,.086,-.765-i*.523,-.657-i*.523,80.816,81.062,pino,'Madera')
def nave():
    M.map=en
    q=[(-.716,5.792),(23.196,5.792),(23.19,17.184),(16.346,17.151),(16.332,18.231),(.591,18.373),(-.487,18.39)]
    M.prism([(u,v,69.246)for u,v in q],[(u,v,87.745)for u,v in q],scale(piedra,.931),mu)
    frente(4.959)
    pared('nave',.0,-.84,piedra,mu)
    cornisa(-.694,23.289,0,89.146,.23,marco)
    hilera(-.66,23.154,0,88.983,.692)
    cornisa(-.712,23.295,-.001,83.779,.152,sil)
    for i in [4.027,8.35,12.363,16.676]:
        B(i-.386,i+.386,-.15,.297,82.58,89.239,marco,mu)
        cornisa(i-.417,i+.417,.29,89.121,.159,piedra)
        B(i-.41,i+.41,-.162,.342,83.634,83.751,sil)
    # Mechinales y huecos altos con guardapolvo de piedra, reja y vidrio en el fondo.
    for i in [1.731,3.015,5.565,6.042,7.364,8.932,11.685,13.512,15.55,17.541,19.99,22.608]:
        z=88.665-M.r.uniform(.0,.13)
        B(i-.057,i+.057,-.015,.009,z-.118,z,scale(torreon,.22))
    for x,r,p,z,h,n in P['muros']['nave']['huecos'][:2]:
        dovelas(x,z,r,h,.192,-.084,.018,marco,13)
        B(x-r-.02,x+r+.02,-.681,-.636,p-.037,z+h+.032,vidrio,'Cristal')
        for j in range(-2,3):
            a=x+j*.181
            B(a-.016,a+.016,-.397,-.362,p-.015,z+h*sqrt(1-(j*.181/r)**2)+.016,hierro,'Metal')
        for i in range(3):B(x-r-.011,x+r+.011,-.408,-.359,p+.38+i*.466,p+.42+i*.466,hierro,'Metal')
        B(x-r-.047,x+r+.047,-.407,.031,p-.07,p+.023,marco)
    # Portada que puede verse al fondo de la galería. El tímpano y su talla siguen pendientes.
    x=10.313
    B(x-1.12,x+1.12,-.713,-.568,76.68,80.374,sombra,'Madera')
    for j in range(-6,7):
        a=x+j*.153
        B(a-.073,a+.073,-.58,-.54,77.034,79.325,variacion(nogal,.483,.781),'Madera')
    B(x-1.147,x+1.147,-.151,.042,79.278,79.495,piedra)
    arco(x,-.119,79.469,.071,.047,[(0,0),(.998,0),(.998,-.217),(.0,-.254)],piedra)
    for j,t in enumerate([1.051,1.248,1.425]):
        dovelas(x,79.422,t,t-.191,.189,-.062,j*.075+.096,marco,21)
        baqueton(x,j*.075+.109,79.422,t+.129,t-.06,.064,marco)
        for sg in [-1,1]:columna(x+sg*(t+.112),j*.075+.037,77.041,79.476,.095,marco,True)
def capilla():
    M.map=en
    q=[(16.428,.647),(25.683,.647),(25.416,6.124),(23.189,6.079),(23.267,4.935),(16.346,4.954)]
    M.prism([(u,v,69)for u,v in q],[(u,v,82.894)for u,v in q],piedra,mu)
    frente()
    pared('capilla',.0,-.669,scale(piedra,1.042),mu)
    cornisa(16.448,25.726,.0,82.984,.139,marco)
    B(16.364,25.827,-.036,.233,72.714,76.834,sil,mu)
    B(16.372,25.836,.012,.249,76.781,76.902,piedra)
    x=21.54
    B(x-.441,x+.441,-.652,-.519,81.044,82.309,nogal,'Madera')
    B(x-.349,x+.349,-.522,-.488,81.122,82.213,vidrio,'Cristal')
    for i in range(-2,3):B(x-.015+.153*i,x+.015+.153*i,-.202,-.153,81.064,82.313,hierro,'Metal')
    for i in range(4):B(x-.445,x+.445,-.228,-.184,81.191+.297*i,81.218+.297*i,hierro,'Metal')
    B(x-.516,x+.516,-.507,.099,81.016,81.112,marco)
    paño((25.73,0),(25.42,6.12))
    cornisa(0,6.116,.0,82.982,.147,marco)
def galeria():
    coro()
    rejas()
    nave()
    capilla()
