"""Reconstrucción de trabajo. Escala métrica y coordenadas locales ENU.
San Bartolomé 19, 21, 23. La Picota queda al norte de la línea de cumbrera.
Las tres observaciones originales se consultaron sin guardar sus píxeles en el proyecto.
"""
import os,sys
from pathlib import Path
sys.dont_write_bytecode=True
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent))
from taller_villa import *
F=read(aqui/'Figon.json')
taller.root=Path(os.environ.get('SALIDA',aqui.parent)).resolve()
taller.root.mkdir(exist_ok=True,parents=True)
s,c,l=setup('San Bartolomé y La Picota · Figón')
ref='DGC Edificios y Direcciones 40227, 19, 21 y 23 de San Bartolomé. Consulta exterior sin copia. Cubierta sobre ecos de clase 6 del vuelo PNOA de 2025. Tres alzados aproximados. Sin contraste de campo.'
M=Edificio('Figon_ensayo',(278,-47,84),ref)
cal=col('d7cdb5');teja=col('a17b65');dintel=col('cfb487');sil=col('b99e79')
hierro=col('2b2926');pino=col('774321');nogal=col('543924');pintura=col('f7f2de')
B=M.box
con_huecos(M,F,cal,teja)
def canto(p):
    z=94.93639249-.001951642*(p.x-277)+.418414441*(p.y+47.8)
    return min(z,95.1792061-.022948262*(p.x-277)-.453296264*(p.y+47.8))
def caballete():
    M.map=Vector
    la,lb=map(Vector,F['planos']['cumbrera'])
    M.pipe([la,lb],.116,scale(teja,.931),'Teja',10)
    # Dos conductos visibles en los hastiales y uno apoyado por varios ecos.
    # No se extrapola una forma a los retornos altos sin vecinos.
    for x,y,z,w,h in [(263.64,-50.59,95.64,.42,.49),(292.74,-47.85,95.75,.391,.455),(277.44,-46.84,96.73,.54,.56)]:
        base=canto(Vector((x,y)))-.361
        B(x-w/2,x+w/2,y-h/2,y+h/2,base,z-.266,col('827261'))
        B(x-w*.441,x+w*.441,y-h*.441,y+h*.441,z-.287,z-.029,col('392f27'),'Metal')
        for k in range(4):
            q=z-k*.087
            B(x-w*.607,x+w*.607,y-h*.607,y+h*.607,q-.038,q,col('766454'))
def umbrales(f,clave):
    for t,x,z,w,h,d in F['fachadas'][clave][1]:
        a,b=x-w*.5,x+w*.5;Z=z+h
        T=cal if t=='postigo' else (dintel if t!='desvan' else sil)
        u=.204 if clave=='O' else .255 if clave=='E' else .197
        if t in ('desvan','postigo'):u=.099
        if t=='cochera':u=.116;T=col('af9267')
        recercar(f,a,b,z,Z,d,T,u,True,t in ('puerta','cochera','balcon','oculto'))
        color=pino if t=='puerta' else col('633f31') if t=='cochera' else col('3b3430') if t=='balcon' else nogal
        bastidor(f,a,b,z,Z,d,color,t,.073 if t=='puerta' else .046)
        if t=='cochera':
            B(a-.051,b+.051,-d,.071,86.011,z-.001,col('988975'))
        if t=='reja':
            n=max(1,round(w/.221)-1)
            for i in range(1,n+1):
                u=a+.027+(w-.054)*i/(n+1)
                M.cyl((u,-.069,z+.008),(u,-.069,Z-.004),.013,hierro,res=6)
        if t=='puerta':
            if clave=='N':
                B(a-.14,b+.14,.01,.256,84.531,84.792,col('b5a68f'))
                B(a-.071,b+.071,.004,.161,84.776,84.941,col('bca78b'))
                B(a-.058,b+.058,.006,.10,84.937,85.068,col('a79781'))
                B(x-.237,x+.237,.027,.063,Z+.033,Z+.163,hierro,'Metal')
                # La inscripción de esta placa es demasiado borrosa para leerla con seguridad.
        if t=='balcon':
            centro=14.991 if clave=='N'and 12<x<17 else x
            a,b,d0=(1.174,3.713,.827) if clave=='O' else (centro-.918,centro+.951,.764)
            f.slab(a,b,z,d0,'losa',sil)
            B(a+.024,b-.024,.01,d0-.01,z-.168,z-.123,scale(sil,.779))
            B(a+.063,b-.063,.005,d0-.086,z-.196,z-.166,dintel)
            for k in [a,b]:
                B(k-.014,k+.014,.013,d0+.013,z+.918,z+.992,hierro,'Metal')
            if clave=='N':
                # Soportes en los laterales del balcón, sin prendas temporales.
                u=b if x>16 else a
                M.pipe([(u,.031,z+.969),(u,.981,z+1.009)],.018,hierro,res=7)
def cartel(f,u,z,w,h):
    contorno=[(-.47,0),(.46,0),(.5,.086),(.488,.336),(.5,.565),(.5,.926),(.474,1),(-.471,1),(-.5,.922),(-.492,.58),(-.5,.245),(-.493,.069)]
    M.plate([(u+x*w,z+v*h)for x,v in contorno],.032,.099,col('383839'),'Madera')
    for txt,H,U,Y in [('FIGON ZUTE MENOR',.147,.879,.741),('CORDERO',.21,.724,.421),('ASADO',.204,.568,.116)]:
        escribir(f,txt,u,z+Y*h,.0982,U*w,H*h,pintura)
def farol_puerta(f,u,z):
    B(u-.04,u+.04,.006,.129,z-.20,z+.142,hierro,'Metal')
    M.cyl((u,.07,z-.155),(u,.214,z-.077),.031,hierro,res=6)
    def planta(r,h):return [(u+dx*r,.226+r*dy,z+h)for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    M.prism(planta(.086,-.091),planta(.116,.113),col('bab6a0'),'Cristal')
    M.prism(planta(.15,.102),planta(.032,.19),hierro,'Metal')
    for x,y in zip(planta(.076,-.096),planta(.117,.115)):M.cyl(x,y,.012,hierro,res=4)
    M.prism(planta(.092,-.104),planta(.043,-.156),hierro,'Metal')
def gablete(f):
    v=[(u,.118,canto(f.map((u,0,0)))-.067)for u in [0,*f.u[1:-1],f.w]]
    # La cumbrera no se centra geométricamente en ninguno de los dos alzados.
    eje=[Vector(p[:2])for p in F['planos']['cumbrera']]
    for p in eje:
        if (p-f.xy[0]).length<f.w:
            u=min(f.w,sum((min(max((p-x).dot(t),0.),b-a))for x,t,a,b in zip(f.xy,f.tangent,f.u,f.u[1:])))
            v.append((u,.118,canto(f.map((u,0,0)))-.067))
    v.sort()
    for a,b in zip(v,v[1:]):
        M.prism([a,(a[0],-.03,a[2]),(a[0],-.03,a[2]-.086),(a[0],a[1],a[2]-.086)],
                [b,(b[0],-.03,b[2]),(b[0],-.03,b[2]-.086),(b[0],b[1],b[2]-.086)],teja,'Teja')
        n=round((b[0]-a[0])/.202)
        for k in range(n):
            u,vv,z=Vector(a).lerp(Vector(b),(k+.463)/n)
            M.cyl((u,-.012,z-.012),(u,.158,z-.025),.081,scale(teja,M.r.uniform(.76,1.121)),'Teja',7)
def atar(f,x,X,h,H,dip=.06,d=.087,r=.012):
    cortes=[x,X]+[x+(X-x)*u for u in [.107,.346,.607,.833]]+[s for s in f.u[1:-1]if x<s<X]
    def altura(s):
        v=(s-x)/(X-x)
        return h+(H-h)*v-dip*sin(pi*v)
    M.pipe([(s,d,altura(s))for s in sorted(cortes)],r,hierro,res=6)
def murete():
    info=read(aqui/'Parapeto.json')
    puntos=info['parapeto_m']
    f=Paño(M,[p[:2]for p in puntos])
    h=info['espesor_estimado']/2
    for i,(a,b) in enumerate(zip(f.u,f.u[1:])):
        za=puntos[i][2];zb=puntos[i+1][2]
        M.plate([(a,82.08),(b,82.08),(b,zb-.108),(a,za-.108)],-h,h,col('a39278'),'Mampostería')
        n=max(1,round((b-a)/.437))
        for j in range(n):
            x=a+j*(b-a)/n+.003;X=a+(j+1)*(b-a)/n-.003
            u=za+(zb-za)*(x-a)/(b-a);v=za+(zb-za)*(X-a)/(b-a)
            M.plate([(x,u-.125),(X,v-.125),(X,v),(x,u)],-h-.021,h+.027,scale(col('948672'),M.r.uniform(.78,1.127)))
def oeste(f):
    gablete(f)
    esquina(f,0,83.46,92.99,sil)
    cartel(f,2.911,86.722,1.49,.622)
    for u in [1.71,4.35]:farol_puerta(f,u,86.958)
    # Distintivo y placa suspendida de la esquina. Sin teléfonos ni otros datos de contacto.
    B(2.054,2.228,.035,.057,86.148,86.487,col('20416f'),'Metal')
    escribir(f,'R',2.141,86.214,.056,.121,.207,pintura)
    atar(f,.025,f.w,89.482,89.466,.078,.073,.014)
    atar(f,.025,f.w,89.505,89.541,.106,.091,.012)
    atar(f,.032,f.w,91.74,89.831,.048,.125,.015)
    M.pipe([(.128,.134,89.394),(.463,.135,89.409),(.497,.137,91.665),(.805,.142,91.601)],.017,hierro,res=7)
    f.lamp(f.w-.327,89.207)
def este(f):
    gablete(f)
    esquina(f,f.w,85.887,92.937,sil,-1)
    cartel(f,7.77,88.927,1.379,.694)
    for x in [5.058,7.593]:
        B(x-.15,x+.15,.038,.074,88.021,88.477,col('e4c176'),'Metal')
        for d,r,c in [(.077,.125,'b2412a'),(.084,.093,'394a64')]:
            M.cyl((x,d-.008,88.299),(x,d,88.299),r,col(c),'Metal',14)
        M.plate([(x-.081,88.244),(x-.063,88.223),(x+.078,88.35),(x+.061,88.373)],.082,.089,col('ba4934'),'Metal')
    B(7.658,8.243,.014,.066,87.452,87.984,col('aea799'),'Metal')
    for x in [7.705,7.962]:
        B(x,x+.112,.063,.071,87.790,87.904,col('655f4c'),'Cristal')
    atar(f,2.99,f.w,88.93,88.836,.068,.134)
    atar(f,3.324,f.w,88.893,88.784,.171,.156)
    M.pipe([(3.841,.08,92.019),(3.424,.076,91.741),(3.441,.072,89.221),(3.772,.077,88.809),(4.13,.098,88.701)],.025,hierro,res=7)
    f.lamp(f.w-.039,89.959)
def norte(f):
    alero(f,lambda x:canto(f.map((x,0,0))),.553,.453)
    esquina(f,0,85.89,92.936,sil)
    esquina(f,f.w,83.47,93.001,sil,-1)
    for i in range(3):
        atar(f,0,f.w,88.834+.046*i,88.971+.064*i,.136+.029*i,.113+.019*i,.019 if i==0 else .013)
    f.drain(19.642,84.243,92.879,.594,'928f85')
    f.drain(f.w-.269,83.471,92.942,.584,'74746c')
    f.lamp(f.w-.384,88.250)
    B(f.w-.233,f.w-.043,.018,.193,88.082,88.371,col('4b4a45'),'Metal')
    B(f.w-.305,f.w-.232,.104,.83,87.568,87.997,col('404037'),'Metal')
    for h in [87.552,87.997]:B(f.w-.31,f.w-.227,.094,.851,h,h+.025,hierro,'Metal')
    # Soportes cerámicos, bajantes y antena se estiman a partir de las vistas.
    for x,z in [(19.219,92.281),(f.w-.652,92.322)]:
        B(x-.029,x+.029,.01,.51,z,z+.034,hierro,'Metal')
        for j in range(4):
            d=.131+j*.104
            M.cyl((x,d,z+.034),(x,d,z+.149),.032,col('565748'),'Cristal',7)
    x=6.126
    M.cyl((x,.106,88.799),(x,.224,94.139),.023,col('787368'),res=6)
    M.cyl((x-.51,.224,94.031),(x+.51,.224,94.031),.016,hierro,res=6)
    for k in range(7):
        a=x-.49+.158*k;r=.15+.036*k
        M.cyl((a,.22-r,94.035),(a,.22+r,94.035),.009,hierro,res=5)
caballete()
murete()
for clave,(xy,vanos) in F['fachadas'].items():
    f=Paño(M,xy)
    umbrales(f,clave)
    if clave=='O':oeste(f)
    if clave=='E':este(f)
    if clave=='N':norte(f)
    if clave=='S':alero(f,lambda x:canto(f.map((x,0,0))),.267,.418,False)
estaciones={k:camara_ajustada(s,l,q,k)for k,q in F['camaras'].items()}
camera(s,l,(256.622,-25.634,90.34),(274.672,-44.022,89.234),25)
s.render.resolution_x=1440;s.render.resolution_y=904;s.render.threads=2
info=dict(sustituye_visual=F['partes'],sobre_parte=[],origen=F['origen'],vano=F['cuerpo']['vanos'],
   mobiliario="SanBartolome/Limites.json",estado=F['estado'],limites=F['limites'],referencia=ref,control='SanBartolome/Figon.json',
   aproximados=['F1019-00-002','F1020-00-001','F1022-00-001','F1022-00-002'],
   otros='Murete exterior según Parapeto.json. Testero oeste de 1019 fuera del inventario inicial. Tramo estrecho de 1021 y sur sin lectura suficiente.')
suelo_estudio(s,aqui/'Barrio.json')
write(s,M,info)
if os.getenv('VISTAS'):
    s.render.resolution_x=450;s.render.resolution_y=800;s.render.resolution_percentage=100
    s.cycles.samples=int(os.getenv('MUESTRAS',5));s.render.threads=2
    for k,cam in estaciones.items():
        s.camera=cam;s.render.filepath=str(taller.root/'Capturas'/(k+'.png'))
        bpy.ops.render.render(write_still=True)
