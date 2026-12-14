"""Blender 4.3.2. Dos estudios separados en metros. Las referencias visuales no se importan.
Los polígonos y las cotas de cubierta se leen de la base DGC y de Formas.json.
El relieve es un alzado de lectura exterior sobre un volumen cerrado.
"""
from pathlib import Path
import math,sys,os,json
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parents[1]/'Geometria'))
import taller
from taller import *
dest=Path(os.getenv('SALIDA_TALLER',aqui))
dest.mkdir(parents=True,exist_ok=True)
taller.root=dest
formas=read(aqui/'Formas.json');d=read(aqui/'Ajuste.json')
z0=read(aqui.parents[1]/'Nube'/'suelo2025.json')
def zsuelo(p):
    u=(152.5-p[1])*2;v=(152.5+p[0])*2;i=int(u);j=int(v);u-=i;v-=j
    if u+v<=1:return (1-u-v)*z0[i][j]+u*z0[i+1][j]+v*z0[i][j+1]
    return (u+v-1)*z0[i+1][j+1]+(1-u)*z0[i][j+1]+(1-v)*z0[i+1][j]
def P(q,h):return Vector((q[0],q[1],h))
def tinta(h):return col(h)
hierro=tinta('24272a');gris=tinta('585452');grafito=tinta('353035');plomo=tinta('928b82')
zinc=tinta('8b9599');bronce=tinta('9c754c');arena=tinta('c9b191');dintel=tinta('d5bc93')
ocre=tinta('b59165');sillar=tinta('bca483');mortero=tinta('aea28d');marron=tinta('674732')
nogal=tinta('4b3631');nogal2=tinta('654843');vidrio=tinta('607079');vidrio2=tinta('4d5b5e')
sombra=tinta('241d1c');teja=tinta('9c6047');canal=tinta('ab674b');cal=tinta('d8cbb8')
crema=tinta('e2d7c6');rose=tinta('745754');terra=tinta('995947');hoja=tinta('50633d')
def tono(c,a=.92,b=1.065):return scale(c,M.r.uniform(a,b))
def principio(nom,centro,ref):
    global s,M,c,luces,fichas,contactos,camaras,rd
    s,c,luces=setup(nom)
    s.render.resolution_x=1440;s.render.resolution_y=904
    s.render.threads=int(os.getenv('HILOS','2'))
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    M=Model(nom+'_estudio',centro,ref)
    rd=M.r;fichas=[];contactos=[];camaras=[]
def activar(i,j,suelo):
    # Longitud hacia la derecha del observador, profundidad positiva hacia el exterior.
    global A,t,n,L,h0,cara,loc
    q=parts[i][1][0]
    A=Vector(q[(j+1)%len(q)]);B=Vector(q[j]);t=(B-A).normalized()
    n=Vector((t.y,-t.x));L=(B-A).length;h0=suelo
    cara=f'F{i:04d}-00-{j:03d}'
    loc=lambda x,y:A+x*t+y*n
    M.map=lambda v:P(loc(v[0],v[1]),h0+v[2])
def perfil(etiqueta,ini,fin,vuelo,zmin,zmax):
    f=lambda p:[round(v,5) for v in loc(*p)]
    puntos=[f(q) for q in [(ini,vuelo),(fin,vuelo),(fin,-.001),(ini,-.001)]]
    referencia=cara if cara!='F0527-00-003' or fin<=L else ('F0527-00-002' if ini>L else 'F0527-00-003 / F0527-00-002')
    contactos.append(dict(elemento=referencia+' · '+etiqueta,puntos=puntos,alto=round(zmax-zmin,4),Zinferior=round(h0+zmin,4),Zsuperior=round(h0+zmax,4)))
def vano(nombre,x,w,z,H):
    etiqueta=cara
    if cara=='F0527-00-003':
        if x-w/2>L:etiqueta='F0527-00-002'
        elif x+w/2>L:etiqueta='F0527-00-003 / F0527-00-002'
    fichas.append(dict(frente=etiqueta,tipo=nombre,centro_xy_m=[round(v,4)for v in loc(x,0)],
                 ancho_m=round(w,3),base_local_m=round(h0+z,3),alto_m=round(H,3)))
def hueco(x,w,z,H,madera,modo='vidrio',nhojas=2,borde=.035,d0=.036,ref=None):
    """Ejes según constatación visual. Sin atravesar el volumen ni abrir un paso."""
    a=x-w/2;b=x+w/2;c=z+H
    vano(ref or modo,x,w,z,H)
    M.box(a-.022,b+.022,-.007,d0,z-.02,c+.02,sombra,'Madera')
    r=.012
    for p,q in [(a,a+borde),(b-borde,b)]:
        M.box(p,q,d0-.01,d0+.038,z,c,tono(madera),'Madera')
    for u,v in [(z,z+borde),(c-borde,c)]:
        M.box(a,b,d0-.005,d0+.039,u,v,tono(madera),'Madera')
    des=(w-2*borde)/nhojas
    for j in range(nhojas):
        p=a+borde+j*des+r*.35;q=p+des-r
        base=z+borde;techo=c-borde
        M.box(p,q,d0-.002,d0+.022,base,techo,tono(madera),'Madera')
        if modo=='vidrio':
            M.box(p+.037,q-.037,d0+.019,d0+.026,base+.051,techo-.049,tono(vidrio if j==0 else vidrio2),'Cristal')
            for k in [p,q-.022]:M.box(k,k+.022,d0+.015,d0+.036,base,techo,tono(madera),'Madera')
        elif modo=='mallorquina':
            count=max(5,int((techo-base-.12)/.054))
            for k in range(count):
                y=base+.056+(techo-base-.12)*k/count
                M.plate([(p+.028,y),(q-.028,y),(q-.028,y+.031),(p+.028,y+.031)],d0+.019,d0+.039,tono(madera,.65,.82),'Madera')
            for u in [base+.03,techo-.055]:
                M.box(p+.021,q-.021,d0+.02,d0+.038,u,u+.025,tono(madera),'Madera')
        elif modo=='tabla':
            for k in range(5):
                step=(q-p-.044)/5
                l=p+.021+k*step
                M.box(l,l+step-.007,d0+.019,d0+.033,base+.04,techo-.04,tono(madera,.82,1.10),'Madera')
            for y in [base+.17,techo-.18]:
                M.box(p+.012,q-.012,d0+.024,d0+.041,y,y+.085,tono(madera),'Madera')
def marco(x,w,z,H,ancho=.12,material=arena,revelo=.098,cornisa=0,umbral=True):
    a=x-w/2;b=x+w/2;top=z+H
    for a0,b0 in [(a-ancho,a),(b,b+ancho)]:
        M.box(a0,b0,-.013,revelo,z,top,tono(material))
    M.box(a-ancho,b+ancho,-.013,revelo+.002,top,top+ancho*.92,tono(material))
    if umbral:M.box(a-ancho,b+ancho,-.013,revelo+.012,z-ancho*.62,z,tono(material))
    if cornisa:
        for i in range(2):
            dx=.023*(i+1)
            M.box(a-ancho-dx,b+ancho+dx,.015,revelo+dx,top+ancho*.92+i*.038,top+ancho*.92+(i+1)*.038,tono(dintel))
        for jj in (a-.03,b):
            M.box(jj,jj+.031,revelo-.001,revelo+.021,z,top,tono(dintel))
def reja(x,w,z,H,vuelo=.144):
    a=x-w*.5;b=x+w*.5
    for u in [z+.08,z+H-.08]:M.box(a-.04,b+.04,vuelo-.022,vuelo+.009,u-.017,u+.018,grafito,'Metal')
    count=max(5,round(w/.123))
    for j in range(count+1):
        p=a+w*j/count;M.cyl((p,vuelo,z-.06),(p,vuelo,z+H+.09),.011,hierro,'Metal',6)
        M.cyl((p,vuelo,z+H+.09),(p,vuelo,z+H+.14),.013,grafito,'Metal',5,.002)
    for u in [a,b]:
        for y in [z+.08,z+H-.08]:M.cyl((u,vuelo,y),(u,.001,y),.014,grafito,'Metal',6)
def rizo(x,y,z,r,signo):
    p=[]
    for i in range(8):
        a=.33+i*.71;R=r*(1-i*.085)
        p.append((x+signo*(R*math.cos(a)),y,z+R*math.sin(a)))
    M.pipe(p,.006,hierro,'Metal',4)
def balcon(x,w,z,vuelo,H=.99,adorno=True):
    a=x-w/2;b=x+w/2;y=vuelo-.026
    for dx,dz,tint in [(.0,.0,arena),(.029,.053,dintel),(.043,.092,sillar)]:
        M.box(a-dx,b+dx,-.012,vuelo+dx,z-.17+dz,z-.117+dz,tono(tint))
    for h in [z+.018,z+.19,z+H]:
        M.box(a,b,y-.019,y+.014,h,h+.025,hierro,'Metal')
        for u in [a,b]:M.box(u-.015,u+.015,.014,y+.002,h,h+.025,hierro,'Metal')
    n0=max(2,round(w/.138));n1=max(1,round(vuelo/.132))
    for k in range(n0+1):
        u=a+k*w/n0;ini=z+.188 if k not in [0,n0] else z+.02
        M.cyl((u,y,ini),(u,y,z+H),.009 if k not in [0,n0]else .015,hierro,'Metal',6)
    for k in range(n1):
        for u in [a,b]:
            M.cyl((u,.044+(y-.044)*k/n1,z+.02),(u,.044+(y-.044)*k/n1,z+H),.009,hierro,'Metal',5)
    if adorno:
        n2=max(2,round(w/.405))
        for j in range(n2):
            u=a+(j+.50)*w/n2
            M.pipe([(u-.202,y,z+.045),(u-.115,y,z+.116),(u,y,z+.164),(u+.115,y,z+.116),(u+.202,y,z+.045)],.007,hierro,'Metal',4)
            if j%2==0 or n2<=5:
                rizo(u-.091,y,z+.098,.062,-1);rizo(u+.091,y,z+.098,.062,1)
    perfil('vuelo de balcón',a-.044,b+.044,vuelo+.045,z-.171,z+H+.03)
def zocalo(a,b,base,top,libres,color):
    for u,v in libres:
        M.box(u,v,-.015,.027,base,top,color)
        k=0
        while base+k*.194<top-.05:
            p=u+.012;z=base+k*.194
            while p<v-.10:
                q=min(v-.012,p+rd.uniform(.181,.412));y=min(z+rd.uniform(.130,.186),top-.009)
                if q-p>.09 and y-z>.041:
                    polygon=[(p+.017,z+.012),(q-.043,z+.008),(q-.009,z+.047),(q-.013,y-.003),(p+.021,y),(p+.003,y-.032)]
                    M.plate(polygon,.021,rd.uniform(.031,.043),tono(mortero,.73,1.08))
                p=q+rd.uniform(.009,.032)
            k+=1
def rafal(a,b,z,dz,vuelo,y0,tono_mad):
    def cubierta(v):
        x,y,h=v
        return M.map((x,y,h+z+dz*(x-a)-.198*y))
    M.box(a,b,y0,vuelo,-.094,-.023,tono_mad,'Madera',mapper=cubierta)
    M.box(a-.006,b+.006,y0-.003,vuelo+.02,-.023,.024,teja,'Teja',mapper=cubierta)
    M.box(a,b,vuelo-.021,vuelo+.02,-.131,-.011,tono(tono_mad),'Madera',mapper=cubierta)
    count=max(3,round((b-a)/.382))
    for k in range(count):
        u=a+(b-a)*(k+.5)/count
        M.box(u-.046,u+.046,y0-.008,vuelo+.002,-.192,-.068,tono(tono_mad),'Madera',mapper=cubierta)
    count=round((b-a)/.194)
    for k in range(count):
        u=a+(b-a)*(k+.5)/count
        M.cyl((u,vuelo-.23,.019),(u,vuelo+.046,.016),.046,tono(canal,.81,1.08),'Teja',6,mapper=cubierta)
def canalon(a,b,z,dz,vuelo):
    M.cyl((a,vuelo,z),(b,vuelo,z+dz),.063,zinc,'Metal',8)
    for p in (a,b):M.cyl((p-.021,vuelo,z+(p-a)*dz/(b-a)),(p+.021,vuelo,z+(p-a)*dz/(b-a)),.068,plomo,'Metal',8)
def remate(q1,q2,z1,z2,lado,vuelo=.08):
    # Línea de borde derivada del ajuste, sin inventar vanos en las traseras.
    p,q=Vector(q1),Vector(q2);n=Vector((-(q-p).y,(q-p).x)).normalized()*lado
    sup=[P(p-n*.015,z1),P(q-n*.015,z2),P(q+n*vuelo,z2),P(p+n*vuelo,z1)]
    M.prism([v-Vector((0,0,.118))for v in sup],sup,teja,'Teja',Vector)
def borde(i,lados,vuelo=.091):
    q=parts[i][1][0]
    for j in lados:
        a=q[j];b=q[(j+1)%len(q)]
        def zs(q):return min(formas[str(i)]['puntos'],key=lambda f:math.dist(q,f[:2]))[2]
        remate(a,b,zs(a)-.018,zs(b)-.018,1,vuelo)
def subir_camara(nom,xy,target,lens):
    z=zsuelo(xy)+1.65
    cam=camera(s,luces,P(xy,z),target,lens)
    cam.name=nom;camaras.append(cam)
def cerrar(info):
    pref=M.name.rsplit('_',1)[0].lower()
    jsonmov='mobiliario_'+pref+'.json'
    (dest/jsonmov).write_text(json.dumps(contactos,ensure_ascii=False,indent=2)+'\n')
    info.update(mobiliario=jsonmov,escala_m=1.,lectura_pie_camara_m=1.65,creditos=d['credito'],control='Ajuste.json',formas='Formas.json',
                vanos_de_lectura=fichas,camaras=[dict(id=o.name,lente_mm=o.data.lens,xyz=list(o.location))for o in camaras])
    rend=os.getenv('PINTAR')
    os.environ.pop('RENDER',None)
    write(s,M,info)
    if rend:
        (dest/'Capturas').mkdir(exist_ok=True)
        s.cycles.samples=int(os.getenv('MUESTRAS',6))
        s.render.resolution_percentage=int(os.getenv('PORCENTAJE',72))
        for cam in camaras:
            if rend!='1' and cam.name not in rend.split(','):continue
            s.camera=cam;s.render.filepath=str(dest/'Capturas'/(cam.name+'.png'))
            bpy.ops.render.render(write_still=True)
def eulogio():
    principio('Eulogio',(-21.09,14.53,95.05),'DGC 40227, 0506 y 0507. LiDAR PNOA de 13/09/2025. Lectura de datos exteriores según DGC de 13/04/2015 y catálogo del PECH, fichas 346 y 347. Geometría propia sin fotos externas. Ver Arte/Subida/Frentes.')
    M.envelope(formas['506'],92.895,crema,teja)
    M.envelope(formas['507'],93.90,cal,tinta('925944'))
    borde(506,[0,1,2],.145);borde(507,[2],.112)
    activar(506,5,95.10)
    # Dos ejes de fachada, acceso al sur, balcón sobre el hueco enrejado, galería continua.
    p,q=2.073,5.816
    M.box(.014,p-.699,-.017,.014,-.4,.74,tinta('c9bba5'))
    M.box(p+.696,4.52,-.017,.017,-.421,.743,tinta('bbad98'))
    zocalo(.01,L,-.39,.716,[(4.52,L-.014)],tinta('ccbfac'))
    marco(p,1.084,.082,2.117,.151,arena,.112,0,False)
    hueco(p,1.084,.082,2.117,nogal,'tabla',2,.044,ref='Puerta de dos hojas')
    M.cyl((p+.073,.081,1.197),(p+.073,.136,1.197),.029,bronce,'Metal',8)
    M.box(p-.698,p+.701,.003,.121,-.104,.082,tono(sillar))
    M.box(p-.087,p+.088,.112,.129,2.216,2.319,crema)
    M.box(p-.986,p-.706,.005,.134,1.536,1.804,gris,'Metal')
    M.box(p-.955,p-.734,.133,.151,1.724,1.744,hierro,'Metal')
    marco(q,1.169,.844,1.391,.082,cal,.056)
    hueco(q,1.169,.844,1.391,nogal2,'mallorquina',3,.036,ref='Ventana baja con reja')
    reja(q,1.286,.772,1.602,.156)
    M.box(q-.686,q+.687,.005,.108,.717,.821,tono(sillar))
    for j,u in enumerate([p,q]):
        ancho=1.392 if j==0 else 1.09
        marco(u,ancho,2.904,1.808,.149 if not j else .045,dintel if not j else cal,.091,1 if not j else 0)
        hueco(u,ancho,2.904,1.808,tinta('5a453a'),'vidrio',2,.052,ref='Balcón individual')
        balcon(u,1.62 if j==0 else 1.40,2.90,.424,.958)
    balcon(L/2,L-.112,5.632,.494,.985)
    hueco(1.727,.676,6.127,1.085,nogal2,'mallorquina',2,.04,ref='Ventana alta de galería')
    hueco(4.788,.947,5.663,1.855,nogal,'tabla',2,.045,ref='Puerta alta de galería')
    for u in [.128,2.046,4.089,5.855,L-.104]:
        top=7.745+u*.018
        M.cyl((u,.473,6.574),(u,.473,top),.019,grafito,'Metal',6)
        M.box(u-.047,u+.047,.406,.509,top-.097,top+.051,tono(nogal),'Madera')
    rafal(-.071,L+.003,7.99,.018,.642,-.056,nogal)
    # Trayectoria de cableado, luminaria de caja y placa exterior sin grafismo.
    M.pipe([(.003,.060,5.278),(1.581,.071,5.260),(3.182,.096,5.322),(4.433,.064,5.243),(L,.075,5.316)],.014,gris)
    M.pipe([(.00,.051,5.084),(1.821,.063,5.137),(3.315,.096,5.006),(5.093,.065,5.276),(L,.036,5.186)],.009,hierro)
    M.pipe([(3.239,.054,5.335),(3.369,.052,4.33),(3.331,.061,2.707),(3.196,.083,2.38)],.015,gris)
    M.box(3.045,3.333,.008,.113,2.267,2.59,tono(plomo),'Metal')
    M.box(3.721,4.055,.005,.057,2.793,3.206,tono(tinta('c9bfaf')))
    M.box(3.744,4.032,.05,.067,2.824,3.173,tono(tinta('ddd2c1')))
    M.pipe([(q-.654,.252,2.825),(q-.654,.252,2.474),(q-.655,.124,2.408),(q-.655,.092,2.286)],.042,cal,'Metal')
    perfil('zócalo de mampostería',.004,L-.005,.048,-.36,.74)
    perfil('buzón y jambas',p-.99,p+.71,.16,-.117,2.38)
    perfil('ventana enrejada',q-.718,q+.718,.181,.702,2.903)
    # El paño de la entrada se retranquea 1,35 m respecto al siguiente.
    activar(507,6,95.052)
    zocalo(0,L,-.43,.596,[(.006,1.135),(2.259,L-.007)],tinta('c8beaf'))
    hueco(1.725,1.041,.012,2.048,tinta('705455'),'tabla',2,.048,ref='Acceso al fondo del quiebro')
    M.box(1.027,2.439,-.006,.136,2.064,2.316,nogal,'Madera')
    M.box(1.435,1.634,.003,.033,2.388,2.517,tono(cal))
    M.box(1.631,1.783,.136,.203,2.091,2.243,grafito,'Metal')
    M.box(1.665,1.75,.194,.217,2.12,2.225,vidrio,'Cristal')
    M.cyl((1.779,.082,1.143),(1.779,.122,1.143),.024,bronce,'Metal',7)
    hueco(.941,.798,3.707,1.074,rose,'mallorquina',2,.04,ref='Contraventana del paño retranqueado')
    M.pipe([(.00,.063,5.22),(1.128,.054,5.175),(2.316,.064,5.038),(L-.019,.054,5.004)],.015,gris)
    M.pipe([(L-.092,.06,2.312),(L-.073,.058,3.348),(L-.103,.052,4.116),(L-.103,.055,5.42)],.012,grafito)
    M.box(L-.185,L-.042,.012,.079,2.776,2.976,tono(plomo),'Metal')
    perfil('frente de la entrada',.003,L-.009,.048,-.389,.66)
    perfil('hojas de madera',1.148,2.312,.122,-.082,2.068)
    perfil('dintel y foco',1.015,2.454,.221,2.022,2.324)
    activar(507,5,95.015)
    zocalo(.01,L,-.367,.633,[(.011,L-.007)],cal)
    M.box(.115,.391,.004,.119,1.276,1.734,zinc,'Metal')
    M.box(.561,.848,.004,.134,1.232,1.684,grafito,'Metal')
    M.box(.548,.855,.119,.172,1.618,1.655,hierro,'Metal')
    M.pipe([(.00,.041,5.042),(.717,.054,5.149),(L,.055,5.3)],.014,gris)
    perfil('cajas del retorno',.1,.867,.178,1.19,1.757)
    activar(507,4,94.980)
    ancho=L+1.00
    zocalo(.01,L,-.35,.728,[(.021,L-.021)],tinta('cbbda7'))
    xw=2.843
    marco(xw,1.225,.94,1.402,.083,cal,.054)
    hueco(xw,1.225,.94,1.402,nogal2,'mallorquina',3,.038,ref='Ventana baja enrejada del saliente')
    reja(xw,1.331,.856,1.66,.136)
    hueco(2.93,.892,4.088,1.056,rose,'mallorquina',2,.039,ref='Contraventana del saliente')
    M.pipe([(.012,.049,5.325),(.691,.051,5.34),(2.579,.051,5.223),(ancho-.016,.037,5.333)],.015,gris)
    M.pipe([(.069,.085,-.132),(.068,.086,1.532),(.072,.093,5.669),(.07,.184,6.122),(.075,.206,6.279)],.052,zinc,'Metal',9)
    M.cyl((.069,.085,-.115),(.068,.086,1.169),.056,grafito,'Metal',9)
    for h in [.49,1.26,3.765,5.586]:M.cyl((.069,.087,h),(.069,.087,h+.039),.069,gris,'Metal',8)
    rafal(-.031,ancho+.048,6.435,-.005,.183,-.062,tinta('796453'))
    canalon(-.104,ancho+.034,6.292,.063,.213)
    perfil('bajante vista',-.016,.139,.174,-.145,5.718)
    perfil('paño bajo',.004,L-.008,.043,-.283,.737)
    perfil('reja',xw-.715,xw+.715,.16,.774,2.685)
    # No se modelan las jambas del muro de contención ni el brocal hasta medir sus apoyos.
    M.map=Vector
    floor2025(s,luces,(-20,17),25)
    subir_camara('Eulogio_Giro',(-9.784,19.238),(-20.24,17.956,97.771),22.2)
    subir_camara('Eulogio_Entrada',(-13.955,15.151),(-20.944,17.397,97.777),19.6)
    subir_camara('Eulogio_Conjunto',(-10.534,13.376),(-21.495,14.31,98.611),20.70)
    cerrar(dict(proyecto='Plaza de Eulogio Horcajo y Subida El Salvador',sustituye_visual=[506,507],sobre_parte=[],
                descripcion='Cubiertas de 2025 y diez huecos visibles de dos alzados. El retranqueo noroeste de 0506 solo afecta a la coronación visual. Conservar íntegra la colisión catastral de las dos partes.',
                provisional='La fachada de la Subida por el norte solo recoge el volumen, el revoco y el borde de cubierta. Posición y medidas de cada hueco, acabados, encuentros con las casas vecinas y terraza sin comprobación de campo. No abrir el paso de la esquina.'))
if __name__=='__main__' and os.getenv('MODELO','ambos') in ('ambos','Eulogio'):eulogio()
def maceta(x,y,z,r):
    M.cyl((x,y,z),(x,y,z+r*1.52),r*.66,tono(terra),'Piedra',8,r)
    M.cyl((x,y,z+r*1.32),(x,y,z+r*1.56),r*1.06,tono(terra),'Piedra',8)
    M.cyl((x,y,z+r*1.53),(x,y,z+r*1.58),r*.92,tono(marron),'Piedra',8)
    for k in range(5):
        h=rd.uniform(2.2,3.98)*r
        a=tau*k/5;u=x+r*.78*math.cos(a);v=y+r*.76*math.sin(a)
        M.cyl((x,y,z+r*1.5),(u,v,z+h),.006,tono(hoja),'Madera',4,.003)
        M.sphere((u,v,z+h),rd.uniform(.30,.61)*r,tono(hoja,.76,1.26),'Madera',5,2)
def fernan5():
    principio('Fernan5',(13.34,10.97,88.43),'DGC 40227, 0527, 0528 y 0529. LiDAR PNOA de 13/09/2025. Datos exteriores del hastial sur el 13/04/2015 y catálogo municipal de 2016, p. 217 y 218. Geometría propia sin fotos externas. Ver Arte/Subida/Frentes.')
    for j,c0 in zip([527,528,529],['cab59b','cbb59a','c4a684']):
        M.envelope(formas[str(j)],85.156,tinta(c0),tinta('93583d'))
    activar(527,3,88.37)
    largo=(Vector(parts[527][1][0][2])-A).length
    # El paño mantiene sus dos segmentos catastrales. El cambio de dirección es inferior a 0,03 grados.
    M.box(.034,largo-.02,-.018,.021,-1.732,.666,tinta('847566'))
    M.box(.011,.192,-.011,.036,-.1,5.291,tono(sillar))
    for k in range(10):
        M.box(.01,.227 if k%2 else .181,-.017,.053,.092+k*.517,.59+k*.517,tono(mortero))
    # Puerta de dos hojas con paños de madera y rejilla superior.
    p,q,r=2.156,4.114,6.449
    ancho=1.30
    marco(q,ancho,.058,2.139,.094,tinta('ad9271'),.09,0,False)
    hueco(q,ancho,.058,2.139,tinta('684329'),'lisa',2,.039,.037,'Puerta baja de dos hojas')
    for u in [q-.301,q+.301]:
        M.box(u-.237,u+.237,.054,.072,.264,.865,tinta('68452b'),'Madera')
        M.box(u-.184,u+.184,.069,.081,.323,.796,tinta('775130'),'Madera')
        M.box(u-.222,u+.222,.064,.076,1.078,1.959,tinta('3d4441'),'Cristal')
        for k in [-.171,-.088,0,.088,.171]:
            M.cyl((u+k,.094,1.051),(u+k,.094,1.973),.009,hierro,'Metal',6)
        M.box(u-.237,u+.237,.077,.106,1.429,1.445,hierro,'Metal')
    M.cyl((q+.082,.086,1.028),(q+.082,.151,1.028),.036,bronce,'Metal',8)
    M.box(q-.686,q+.68,.015,.153,-.17,.071,tono(sillar))
    M.box(q-.093,q+.098,.086,.117,2.196,2.275,crema)
    # El hueco bajo occidental queda cortado en la consulta. La cota del alféizar es tentativa.
    hueco(p-.248,1.389,.336,1.787,tinta('494033'),'tabla',3,.038,.033,'Hueco bajo enrejado oeste')
    reja(p-.248,1.545,.267,1.953,.145)
    hueco(r,.876,.755,1.327,tinta('634537'),'mallorquina',2,.031,.035,'Ventana baja enrejada este')
    reja(r,.981,.699,1.473,.151)
    for j,u in enumerate([p,r]):
        ancho=1.295 if j==0 else 1.121
        marco(u,ancho,2.824,1.737,.082,tinta('b59571'),.078)
        hueco(u,ancho,2.824,1.737,tinta('735345'),'vidrio',2,.047,.039,'Balcón individual')
        balcon(u,ancho+.241,2.807,.365,.83,False)
        for k in [-.477,0.,.464]:maceta(u+k,.212,2.813,.109)
    # Respiradero oscuro visible bajo el vértice, sin diferenciar carpintería ni dimensión exacta.
    hueco(4.678,.388,5.937,.568,tinta('463933'),'lisa',1,.027,.014,'Respiradero alto parcialmente visible')
    M.box(4.474,4.885,.005,.064,5.912,5.945,tono(arena))
    # Antena en disco, paso de cable exterior, caja y bajante del ala derecha.
    cx=4.95;cz=4.977
    M.pipe([(cx-.104,.026,cz-.13),(cx-.07,.182,cz-.053),(cx,.196,cz)],.018,gris)
    M.cyl((cx-.02,.163,cz-.015),(cx+.021,.213,cz+.016),.281,zinc,'Metal',18,.326)
    M.pipe([(cx+.055,.197,cz-.199),(cx+.139,.301,cz-.221),(cx+.206,.407,cz-.138)],.012,zinc)
    M.cyl((cx+.206,.407,cz-.138),(cx+.201,.365,cz-.082),.028,gris,'Metal',7)
    M.pipe([(.003,.084,4.978),(1.485,.069,4.96),(3.043,.093,4.925),(4.52,.060,4.968),(6.83,.061,4.948),(largo,.067,5.033)],.017,hierro)
    M.pipe([(.02,.082,5.115),(3.006,.109,5.053),(5.07,.083,5.134),(6.143,.097,5.064),(largo-.129,.099,5.012)],.011,gris)
    M.pipe([(5.238,.057,5.019),(5.237,.087,3.442),(5.132,.101,2.779),(5.265,.08,1.748),(5.254,.093,1.417)],.018,grafito)
    M.box(5.067,5.557,.012,.124,1.053,1.462,tinta('c9b9a2'),'Metal')
    for u in [5.107,5.334]:
        M.box(u,u+.166,.123,.132,1.136,1.288,gris,'Metal')
    M.cyl((largo-.116,.08,-.381),(largo-.116,.08,5.815),.043,gris,'Metal',7)
    perfil('zócalo',.008,largo-.015,.028,-1.729,.706)
    perfil('esquina occidental',.01,.227,.056,.092,5.342)
    perfil('reja de poniente',p-1.071,p+.573,.176,.184,2.413)
    perfil('puerta y marco',q-.767,q+.767,.16,-.179,2.318)
    perfil('caja',5.067,5.557,.138,1.052,1.471)
    perfil('reja de levante',r-.543,r+.543,.175,.589,2.337)
    perfil('disco y soporte',cx-.353,cx+.265,.433,cz-.342,cz+.349)
    perfil('bajante',largo-.162,largo-.063,.129,-.383,5.865)
    # Borde de los faldones. La línea se obtiene interpolando los nodos de borde de la malla.
    u0=(Vector(parts[527][1][0][3])-A).length
    for j,x0,x1 in [(3,.0,u0),(2,u0,largo)]:
        nodos=[]
        a,b=Vector(parts[527][1][0][j+1]),Vector(parts[527][1][0][j])
        for x,y,z in formas['527']['puntos']:
            w=Vector((x,y))-a
            if abs(w.cross((b-a).normalized()))<.0001 and -.001<=w.dot((b-a).normalized())<=(b-a).length+.001:
                nodos.append((x0+w.dot((b-a).normalized()),z-h0))
        nodos.sort()
        for (u,z),(v,y) in zip(nodos,nodos[1:]):
            if v-u<.001:continue
            M.plate([(u,z-.142),(v,y-.142),(v,y-.025),(u,z-.025)],-.026,.145,tono(nogal),'Madera')
            M.plate([(u,z-.038),(v,y-.038),(v,y+.024),(u,z+.024)],-.033,.188,tono(canal),'Teja')
            for k in [0,.5]:
                l=u+k*(v-u);m=z+k*(y-z)
                M.cyl((l,-.028,m),(l,.21,m-.01),.044,tono(canal),'Teja',6)
    M.map=Vector
    floor2025(s,luces,(12,10),20)
    subir_camara('Fernan5_Encuentro',(8.638,6.991),(13.779,11.115,90.809),17.66)
    subir_camara('Fernan5_Hastial',(14.478,4.613),(13.71,11.207,91.74),19.135)
    cerrar(dict(proyecto='Fernán González 5 · hastial de la Subida',sustituye_visual=[527,528,529],sobre_parte=[],
                descripcion='Cubierta conjunta de tres partes catastrales. Seis huecos de lectura en el hastial sur. El frente de la dirección de Fernán González se conserva sin deducir huecos.',
                provisional='Cotas de alféizares, respiradero alto, orientación de antena, persianas, macetas, encuentros del hastial con las dos caras vecinas, cierres bajos y estado actual sin medición directa.'))
if __name__=='__main__' and os.getenv('MODELO','ambos') in ('ambos','Fernan5'):fernan5()
