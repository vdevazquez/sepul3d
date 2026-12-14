"""Estudio de la Plaza de España. Usa las hojas de fotointerpretación y huellas, sin fotos proyectadas."""
import sys,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from taller import *
from math import atan2
s,c,light=setup('Castillo · frente y silueta provisionales')
from Castillo.mamposteria import Castillo,aplicar
M=Castillo('Castillo_ensayo',(47.35,-20.64,79),'DGC 0539,0540,0542 · castillo.jpg y regidor.jpg · fotointerpretación sin medir')
F={}
with (root.parent/'Referencias'/'Castillo.csv').open(encoding='utf-8') as f:
    for row in csv.DictReader(f,delimiter=';'):
        F[row['id']]=[float(row[k]) for k in ['d0_m_est','d1_m_est','z0_m_est','z1_m_est']]
P=Vector((47.35,-20.64));Q=Vector((50.69,-11.28))
T=(Q-P).normalized();N=Vector((T.y,-T.x));W=(Q-P).length
obs=read(root/'Techos'/'singulares.json')['Castillo']
base=obs['rasante_plaza_m'][5]
M.reference+=' · apoyo de cubiertas y torres con PNOA LiDAR 2025 · IGN e ITACyL'
def frame(pt):
    x,y,z=pt
    return Vector((*(P+T*x+N*y),z+base))
def local(pt):
    p=Vector(pt)-P
    return p.dot(T),p.dot(N)
M.map=frame
r=M.r
cal=col('bba486');cal2=col('d2bda0');arcilla=col('a78b6e');sombra=col('776a58')
glass=col('28313a');metal=col('393639');madera=col('38251b');luz=col('593821')
guia=col('94775c');calSol=col('e1c7a2')
def pillar(x,y,z0,z1,w,d,m):M.box(x-w/2,x+w/2,y-d/2,y+d/2,z0,z1,m)
# Cuerpo 0540 según contorno original. Descontar únicamente la piel frontal para jambas.
ring=[local(p) for p in parts[540][1][0]]
# Los testeros siguen sus lados exactos hasta el retranqueo del plano de las jambas.
for j,k,u in [(10,9,W),(11,12,0)]:
    xx,yy=ring[k]
    d=u+(xx-u)*(-.225)/yy
    ring[j]=(d,-.225)
    if abs(d-u)>.001:
        ret=[(u,0),(d,-.225),(u,-.225)]
        M.prism([(x,y,-1.62) for x,y in ret],[(x,y,8.91) for x,y in ret],cal)
# Solera enterrada en toda la planta para no confundir los huecos de la piel
# con una pérdida de contacto de la pieza al verificar por rayos.
under=[local(p) for p in parts[540][1][0]]
M.prism([(x,y,-1.71) for x,y in under],[(x,y,-1.61) for x,y in under],cal)
M.prism([(x,y,-1.62) for x,y in ring],[(x,y,8.91) for x,y in ring],cal)
# Hiladas cortadas por los huecos leídos en el registro, sin clonar posiciones.
holes=['PB_izquierda','PB_derecha','PB_portal','P1_izquierda','P1_centro','P1_derecha','P2_izquierda','P2_derecha']
levels=sorted({-1.62,0,.60,1.12,1.5,2.24,2.59,3.54,3.98,4.8,5.25,6.12,6.5,6.88,7.58,8.53,8.91}|{t for h in holes for t in F[h][2:]})
for low,high in zip(levels,levels[1:]):
    v=(low+high)/2
    opened=sorted([(x,X) for x,X,z,Z in [F[k] for k in holes] if z<v<Z])
    gaps=zip([0]+[X for x,X in opened],[x for x,X in opened]+[W])
    for start,end in gaps:
        if end-start<.002:continue
        pos=start
        while end-pos>.002:
            stop=pos+r.uniform(.48,1.17)
            if stop>end-.23:stop=end
            basecolor=cal if low>=3.88 else col('ae9376')
            M.box(pos,stop,-.225,r.uniform(-.003,.009),low,high,scale(basecolor,r.uniform(.804,1.142)))
            pos=stop
for a,b in [(0,4.724),(6.602,W)]:
    M.box(a,b,0,.142,-.72,.38,arcilla)
    M.box(a,b,.006,.173,.38,.49,cal)
    M.box(a,b,.001,.12,.49,.59,cal2)
# Molduras exteriores individuales. No están abiertas al interior.
for k in holes:
    x,X,z,Z=F[k]
    size=.135 if 'P1' not in k else .244
    for side in (-1,1):
        p=x if side<0 else X
        M.box(p,p+side*size,-.071,.054,z-.06,Z+.176,cal2 if 'PB' not in k else cal)
        M.box(p,p+side*.032,-.152,-.007,z,Z,col('674c37') if 'PB' in k else sombra)
        M.box(p+side*size,p+side*(size+.043),-.001,.099,z-.064,Z+.19,arcilla)
        M.box(p,p+side*.046,-.016,.087,z-.038,Z+.074,calSol)
    M.box(x,X,-.131,.057,Z,Z+.152,cal2 if 'PB' not in k else cal)
    M.box(x,X,-.163,-.026,Z-.043,Z,col('533827'))
    if 'PB' in k:
        for xx,d in [(x,-1),(X,1)]:
            for j in range(3 if k!='PB_portal' else 6):
                step=(Z-z)/(3 if k!='PB_portal' else 6)
                M.box(xx+.05*d,xx+.132*d,.034,.071,z+j*step,z+(j+.936)*step,scale(cal,r.uniform(.85,1.145)))
    M.box(x-size-.052,X+size+.052,.036,.13,Z+.135,Z+.19,calSol)
    M.box(x-size,X+size,-.014,.092,z-.097,z,cal2)
    M.box(x,X,-.225,-.139,z,Z,glass if 'PB' not in k else madera,'Cristal' if 'PB' not in k else 'Madera')
    if 'PB' in k:
        # Relieve gráfico de cuarterones, motivo observado en la fotografía.
        nx,nz=(8,8) if k=='PB_portal' else (4,4)
        for i in range(nx):
            x0=x+(X-x)*i/nx;x1=x+(X-x)*(i+1)/nx
            for j in range(nz):
                z0=z+(Z-z)*j/nz;z1=z+(Z-z)*(j+1)/nz
                M.plate([(x0+.012,z0+.014),(x1-.012,z0+.014),(x1-.012,z1-.014),(x0+.012,z1-.014)],-.14,-.098,luz,'Madera')
                M.box(x0+.036,x1-.036,-.1,-.083,z0+.042,z1-.041,scale(madera,r.uniform(.872,1.29)),'Madera')
                M.box(x0+.063,x1-.063,-.085,-.067,z0+.068,z1-.068,scale(madera,r.uniform(.714,1.013)),'Madera')
        p=(x+X)/2
        M.box(p-.017,p+.017,-.142,-.062,z,Z,madera,'Madera')
    elif 'P1' in k:
        p=(x+X)/2
        for a,b in [(x,x+.067),(p-.027,p+.027),(X-.067,X)]:
            M.box(a,b,-.145,-.097,z,Z,madera,'Madera')
        M.box(x,X,-.145,-.09,z,z+.43,madera,'Madera')
        M.box(x,X,-.145,-.091,Z-.085,Z,madera,'Madera')
    else:
        for i in range(4):
            t=x+(X-x)*(i+1)/5
            M.cyl((t,-.034,z),(t,-.034,Z),.019,metal,'Metal',6)
# Envolvente del acceso. Las líneas horizontales son lectura de umbral, no una escalera jugable.
a,b,z,Z=F['PB_tramo']
# Tres bandas horizontales visibles. Geometría contenida en la misma envolvente de control.
for t,d in [(.191,.49),(.396,.32),(.613,.157)]:
    M.box(a,b,-.18,d,-.56,t-.021,scale(arcilla,.718))
    M.box(a,b,.984*d,d+.021,t-.056,t,cal)
# Encuentros lisos y llagas de las jambas inferiores.
for k in holes[:3]:
    x,X,z,Z=F[k]
    for side in (-1,1):
        p=x if side<0 else X
        M.box(p,p+side*.038,-.135,.018,z,Z,scale(guia,.647))
        M.box(p+side*.021,p+side*.078,.045,.099,Z-.053,Z+.162,scale(cal,.812))
    for ux in [x+.13*(X-x),x+.48*(X-x),x+.87*(X-x)]:
        M.box(ux-.009,ux+.009,.05,.058,Z,Z+.132,scale(guia,.72))
# Placas sin texto nominativo.
for k,tint in [('placa',col('686764')),('placa2',col('e1d3bc'))]:
    x,X,z,Z=F[k];M.box(x,X,0,.033,z,Z,tint)
    for i in [x+.032,X-.032]:
        for j in [z+.025,Z-.025]:
            M.cyl((i,.032,j),(i,.04,j),.011,metal,'Metal',5)
# Balcón corrido, ménsulas, macetas y cerrajería.
x,X,z,Z=F['P1_losa']
M.box(x,X,-.051,.659,z,Z-.065,col('70543b'))
M.box(x-.015,X+.015,-.007,.685,Z-.065,Z,cal)
for k in range(12):
    a=x+.38+k*(X-x-.76)/11
    M.box(a-.031,a+.031,0,.595,z-.066,z,metal,'Metal')
    M.cyl((a,.04,z-.252),(a,.488,z),.032,metal,'Metal',6)
for i in [1.32,2.2,4.0,5.63,8.95,9.43]:
    M.cyl((i,.477,z-.202),(i,.477,z-.02),.09,guia,'Teja',8,.147)
    M.sphere((i,.479,z-.197),.131,col('44513a'),'Vegetación',7,4)
z0,z1=F['P1_balcon'][2:]
for xx in [x+.042,X-.042]:
    for j in range(4):
        y=.05+.18*j
        M.cyl((xx,y,z0),(xx,y,z1),.015,metal,'Metal',5)
    M.cyl((xx,0,z1),(xx,.613,z1),.022,metal)
for j in range(62):
    u=x+.04+(X-x-.08)*j/61
    M.cyl((u,.617,z0),(u,.617,z1),.015 if j%10 else .025,metal,'Metal',5)
for t in [z0+.071,z1-.085,z1]:
    M.cyl((x,.617,t),(X,.617,t),.022 if t==z1 else .014,metal)
for x0,x1,z0,z1 in (F['P1_cornisa'],F['P2_alero']):
    for j in range(4):
        M.box(x0-.053,x1+.053,-.025,.072+j*.041,z0+(z1-z0)*j/4,z0+(z1-z0)*(j+1)/4,scale(cal,.735+.122*j))
# Escudo. Solo silueta y relieves de masas. Ninguna atribución heráldica inventada.
xc=5.52
shield=[(xc-.282,7.95),(xc+.282,7.95),(xc+.282,7.24),(xc+.19,7.07),(xc,6.972),(xc-.191,7.07),(xc-.282,7.24)]
M.plate(shield,.0,.213,guia)
M.pipe([(x,.21,z) for x,z in shield+[shield[0]]],.039,cal2,'Piedra',6)
M.box(xc-.305,xc+.305,.079,.26,7.962,8.034,cal)
M.box(xc-.022,xc+.022,.214,.24,7.11,7.95,cal)
M.box(xc-.281,xc+.281,.215,.24,7.482,7.512,cal)
for j in range(5):M.sphere((xc-.264+.132*j,.19,8.08+.07*cos((j-2)*.82)),.071,cal,'Piedra',6,4)
for side in [-1,1]:
    def xx(u):return xc+side*u
    pts=[(.32,7.69),(.46,7.67),(.58,7.75),(.57,7.91),(.76,7.97),(.86,7.79),(.819,7.62),(.97,7.31),(.87,7.09),(1.2,6.96),(1.05,6.94),(.8,7.08),(.66,7.02),(.55,6.855),(.36,6.807),(.43,7.03),(.582,7.266),(.35,7.37)]
    M.plate([(xx(u),v) for u,v in pts],.04,.185,arcilla)
    M.pipe([(xx(x),.169,z) for x,z in [(.87,7.29),(1.118,7.37),(1.175,7.67),(1.029,7.715),(1.095,7.899)]],.048,cal,'Piedra',6)
    M.pipe([(xx(x),.227,z) for x,z in [(.41,7.391),(.25,7.046),(.033,6.865),(.19,6.808),(.308,6.957)]],.049,cal2,'Piedra',6)
for xx,style in [(1.409,0),(3.854,1),(7.188,1),(9.46,0)]:
    pillar(xx,.055,6.6,7.362,.295,.221,cal)
    pillar(xx,.091,6.643,6.73,.391,.287,cal2)
    pillar(xx,.076,7.018,7.087,.367,.247,cal2)
    pillar(xx,.093,7.363,7.422,.394,.326,cal2)
    if style:M.cyl((xx,.114,7.42),(xx,.114,7.69),.189,cal,'Piedra',4,.007)
    else:M.sphere((xx,.108,7.58),.14,cal2)
# Cubierta y reloj.
aa,bb,cc=obs['ajuste']
def fitted_z(x,y):return aa+bb*x+cc*y-base
tab=[(-.11,-3.41),(W+.082,-3.41),(W+.13,.252),(-.192,.252)]
M.prism([(x,y,8.847) for x,y in tab],[(x,y,fitted_z(x,y)-.044) for x,y in tab],guia,'Teja')
for i in range(51):
    x=-.098+(W+.219)*i/50
    M.cyl((x,-3.41,fitted_z(x,-3.41)-.046),(x,.228,fitted_z(x,.228)-.046),.097,col('99745b',r.uniform(.82,1.22)),'Teja',7)
for e in [-.002,W-.013]:
    M.pipe([(e,.095,.15),(e,.095,8.62),(e,.204,8.77),(e,.204,8.92)],.045,metal,'Metal',8)
M.cyl((-.193,.209,8.893),(W+.199,.209,8.893),.066,metal)
M.pipe([(-.09,.254,6.565),(1.32,.224,6.434),(5.4,.221,6.363),(8.64,.225,6.441),(W+.18,.112,6.397)],.016,metal)
x,X,z,Z=F['reloj_cuerpo']
Z+=.274
M.box(x,X,-4.05,-.081,z-.082,Z,cal2)
for i in range(4):
    a=x+(X-x)*i/4
    for j in range(3):
        h=z+(Z-z)*j/3
        M.box(a+.007,a+(X-x)/4,-.094,-.054,h,h+(Z-z)/3-.012,scale(cal2,r.uniform(.849,1.037)))
M.box(x-.082,X+.082,-4.079,.061,Z-.021,Z+.047,arcilla)
for p,side in [(x,-1),(X,1)]:
    pillar(p,-.039,z-.001,Z,.161,.181,guia)
    for h in [z+.11,Z-.125]:
        pillar(p,-.026,h-.067,h+.069,.253,.251,cal)
    M.sphere((p,0,Z+.148),.085,arcilla,'Piedra')
    points=[(p,10.06),(p+side*.072,9.822),(p+side*.498,9.699),(p+side*.683,9.562),(p+side*.692,9.272),(p+side*.534,9.085),(p+side*.15,9.023),(p,9.016)]
    M.plate(points,-.67,-.173,cal)
    M.pipe([(a,-.138,b) for a,b in points[:-1]],.038,guia,'Piedra',6)
center=(x+X)*.5
arch=[(x+(X-x)*i/20,Z+.75*sin(pi*i/20)**2) for i in range(21)]
M.plate(arch,-4.055,-.119,cal)
M.pipe([(a,-.085,h) for a,h in arch],.068,sombra,'Piedra',7)
M.pipe([(a,-.01,h+.042)for a,h in arch],.031,guia,'Piedra',7)
# La silueta bajo el florón se trata como relieve de masa.
M.box(center-.047,center+.047,-.134,-.054,Z+.15,Z+.618,guia)
for side in [-1,1]:
    fore=[(.025,.298),(.16,.405),(.225,.399),(.198,.314),(.14,.326),(.248,.282),(.263,.18),(.206,.146),(.173,.179)]
    M.pipe([(center+side*d,-.068,Z+h)for d,h in fore],.022,guia,'Piedra',6)
M.cyl((center,-.229,Z+.723),(center,-.229,Z+.923),.059,guia,'Piedra',8)
M.sphere((center,-.229,Z+.932),.078,arcilla)
a,b,z0,z1=F['reloj_esfera'];xx=(a+b)*.5;zz=(z0+z1)*.5+.082;R=(b-a)*.5
M.cyl((xx,-.09,zz),(xx,-.031,zz),R+.034,arcilla,'Piedra',48)
M.cyl((xx,-.032,zz),(xx,-.019,zz),R,col('e8e9e9'),'Esmalte',48)
for j in range(60):
    a=pi*.5-tau*j/60
    def point(r,t=0,y=-.008):return (xx+cos(a)*r+sin(a)*t,y,zz+sin(a)*r-cos(a)*t)
    M.cyl(point(.528),point(.558),.008,metal,'Metal',4)
    if j%5:continue
    nums=['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI'][j//5]
    for k,c0 in enumerate(nums):
        dx=(k-(len(nums)-1)*.5)*.043
        a0=0 if c0=='I' else .017
        for t in ([0] if c0=='I' else [1,-1]):
            M.cyl(point(.341,dx+(t*a0 if c0=='X' else 0)),point(.481,dx-t*a0),.009,metal,'Metal',4)
for a0,size in [(10,.447),(.78,.294)]:
    a=pi*.5-tau*a0/60
    M.cyl((xx,.017,zz),(xx+cos(a)*size,.017,zz+sin(a)*size),.021,metal,'Metal',6)
M.cyl((xx,-.006,zz),(xx,.045,zz),.041,metal,'Metal',8)
# Fotografías del cuerpo lateral de la plaza. Piel de 0542 sobre el volumen de referencia.
A=Vector((39.53,-28.32));B=P
w=(B-A).length; t=(B-A).normalized(); n=Vector((t.y,-t.x))
def facade(pt):
    u,v,h=pt
    return Vector((*(A+t*u+n*v),h+base-.36*(1-u/w)))
def rect(x,X,y,Y,z,Z,color,kind='Piedra'):
    M.box(x,X,y,Y,z,Z,color,kind,facade)
rect(0,w,.002,.034,-1.07,8.94,cal)
rect(0,w,.036,.059,.18,3.54,cal2)
rect(0,w,.01,.18,8.69,8.90,guia)
rect(0,w,.034,.084,-.64,.18,arcilla)
for j in range(3):
    for k in range(2):
        xx=[1.93,5.25,8.71][j]
        z=4.05+2.42*k
        rect(xx-.685,xx+.685,.021,.133,z-.14,z+1.415,cal2)
        rect(xx-.536,xx+.536,.132,.153,z,z+1.29,glass,'Cristal')
        for d in range(4):
            q=xx-.41+d*.271
            rect(q-.018,q+.018,.153,.177,z,z+1.29,metal,'Metal')
for a,b in [(2.54,4.63),(5.05,5.79),(7.22,10.05)]:
    rect(a-.146,b+.146,.03,.127,.074,2.966,arcilla)
    rect(a,b,.12,.143,.133,2.795,glass if b-a>1.0 else madera,'Cristal' if b-a>1.0 else 'Madera')
    rect(a,b,.14,.196,.1,.757,madera,'Madera')
    if b-a>1.0:
        q=[(a-.209+(b-a+.418)*i/16,2.964+.655*sin(i*pi/16)**.6) for i in range(17)]
        M.plate(q,.071,.168,calSol,'Piedra',facade)
        rect(a-.168,b+.168,.148,.258,2.847,3.014,calSol)
        M.prism([(a,.174,2.91),(b,.174,2.91),(b,.432,2.74),(a,.432,2.74)],[(a,.174,2.97),(b,.174,2.97),(b,.432,2.80),(a,.432,2.80)],calSol,'Teja',facade)
        for f in [a+.069,(a+b)*.5,b-.069]:rect(f-.024,f+.024,.15,.197,.757,2.78,madera,'Madera')
for i in range(49):
    x=.097+(w-.18)*i/48
    M.cyl((x,-2.36,9.43),(x,.185,8.908),.105,col('95705b',r.uniform(.82,1.18)),'Teja',7,mapper=facade)
M.cyl((0,.18,8.89),(w,.18,8.89),.06,metal,'Metal',8,mapper=facade)
M.pipe([(0,.197,7.63),(2.47,.226,6.936),(6.75,.254,6.258),(w,.218,6.592)],.016,metal,'Metal',6,mapper=facade)
# Torreones. Mínimos cuadrados sobre secuencias de arcos de Parte_0539.
import numpy as np
measures=[]
with (root.parent/'Referencias'/'Silueta.csv').open(encoding='utf-8') as f:
    data=list(csv.DictReader(f,delimiter=';'))
proyeccion=[float(data[1][k]) for k in ['torreon_izq_z_est_m','torreon_central_z_est_m','torreon_der_z_est_m']]
heights=[t['z_90a99_m']['p98']-base for t in obs['torres']]
# Extensión posterior sobre 0539 conservando el patio y las galerías delanteras.
# El cuerpo de referencia 0539 permanece visible y cubre la base en proyecto.
quiebro=read(root/'Castillo'/'quiebro.json')
for tramo in ('alta','baja'):
    M.envelope(quiebro[tramo],86.16,arcilla,col('88624d'))
from Castillo.fabrica import arc,wall
escala=read(root/'Castillo'/'control_niveles.json')
def cel(a,h,r):
    return cos(a*pi/180)*r,sin(a*pi/180)*r,h
for j,((lo,hi),z)in enumerate(zip([(38,56),(19,38),(10,18)],heights)):
    v=np.array(parts[539][1][0][lo:hi]);a=np.column_stack((2*v,np.ones(len(v))));b=(v*v).sum(axis=1)
    cen=np.linalg.lstsq(a,b,rcond=None)[0][:2];rad=np.linalg.norm(v-cen,axis=1)
    R=float(rad.mean())
    x,y=local(cen)
    data={'indices_0539':f'{lo}–{hi-1}','XY_centro':[round(t,4) for t in cen],'radio_m':round(R,4),'sigma_m':round(float(rad.std()),5),'altura_estimacion_previa_foto_m':proyeccion[j],
          'z_p98_interior_m':round(z+base,4),'z_exterior_m':escala['arcos'][j]['cota_base_exterior_m']}
    measures.append(data)
    if lo==38:
        # El borde de piedra queda por delante del faldón de galería.
        perfil=[(0,94.45),(38,94.49),(85,94.56),(147,94.54),(185,94.64),(270,94.28),(360,94.45)]
        loop=arc(x,y,R,np.arange(0.,360.,9.),perfil)
        data.update(wall(M,frame,loop,86.81,23,base,'a99378',step=.31,rough=.057))
    elif lo==19:
        perfil=[(0,96.65),(15,96.56),(30,96.69),(55,96.69),(78,96.82),(89,96.85),(103,96.96),(120,96.81),(144,96.92),(158,97.18),(166,97.38),(184,97.25),(220,96.69),(295,95.99),(360,96.65)]
        loop=arc(x,y,R,np.arange(0.,360.,5.),perfil)
        # Rehundidos sin salida. Sólo las manchas de alto contraste reconocibles
        # en las fotografías. La profundidad efectiva no se ha levantado.
        dark=[(122,95.87,.93),(118,96.30,.57),(126,95.12,.52),(131,96.24,.42),(53,95.93,.89),(24,95.77,.67),(17,95.62,.49)]
        pockets=[(x+dx,y+dy,h,w)for alpha,h,w in dark for dx,dy,_ in [cel(alpha,0,R)]]
        data.update(wall(M,frame,loop,86.87,34,base,'a38f74',step=.298,rough=.062,slots=pockets))
    else:
        # Los tres primeros vértices son la poligonal real y el resto avanza por
        # el arco 10–17. El cuerpo auxiliar antiguo de 0539 queda debajo de la piel.
        def ph(i,h):
            u,v=local(parts[539][1][0][i])
            return (u+.024,v+.024,h)
        loop=[ph(9,94.06),ph(10,94.065)]
        loop+=arc(x,y,R,np.arange(113.,190.,5.),[(110,94.062),(149,94.076),(180,94.08),(190,94.2)])
        loop+=[(8.49,-5.854,94.22),(9.90,-5.846,93.86),(11.79,-5.546,93.81)]
        dark=[(122,93.48,.69),(139,93.55,.62),(152,93.71,.56)]
        pockets=[(x+dx,y+dy,h,w)for alpha,h,w in dark for dx,dy,_ in [cel(alpha,0,R)]]
        data.update(wall(M,frame,loop,85.71,31,base,'a58e73',step=.306,rough=.048,slots=pockets))
        # La bandera de esquina se eleva detrás de la cota del tambor.
        rib=[ph(9,94.112),(11.943,-4.607,94.94),(12.021,-4.984,95.76),
             (12.055,-5.357,95.905),(12.087,-5.666,95.847),ph(7,94.94),
             (11.86,-7.65,94.82),(11.12,-7.65,94.887),(11.07,-5.28,94.23),
             (11.298,-5.235,95.044),(11.59,-5.173,95.462),(11.755,-5.121,95.679),(11.646,-4.876,95.124),(11.691,-4.487,94.683)]
        # La vertical catastral de prueba corta dos máximos contiguos del
        # vuelo sobre el remate de la esquina. La variación se limita a Z > 94.
        def peak(x,y,z):
            lift=max(0,min(1,(z-94.06)/1.686))
            edge=max(0,min(1,(x-11.705)/.321))
            bias=np.interp(y,[-6.19,-5.665,-5.357,-4.984,-4.607],[0,.267,.202,.171,0])
            return x+lift*edge*bias,y,z
        data['resalte']=wall(M,frame,rib,85.99,33,base,'978367',rough=.06,step=.266,estrecho=True,remate=peak)
# Cornisa posterior sobre la teja de la galería. El salto de cubierta se ve en
# la línea de ecos 95,5 → 97,1 y en los tres perfiles fotográficos.
lip=[(-7.431,-7.573,95.791),(-6.977,-7.744,96.118),(-6.656,-7.662,96.237),(-6.26,-7.695,96.297),
     (-5.375,-7.437,96.573),(-5.034,-7.386,96.797),(-4.619,-7.351,96.947),(-4.218,-7.29,96.981),
     (-3.83,-7.18,97.059),(-3.502,-7.101,97.167),(-3.138,-7.19,97.081),(-2.41,-6.968,97.129),
     (-1.974,-6.95,97.199),(-1.6,-7.092,97.099),(-1.261,-7.211,96.873),(-1.261,-8.22,96.42),(-7.431,-8.22,95.79)]
wall(M,frame,lip,94.09,8,base,'a69272',step=.262,rough=.068,estrecho=True)
# La espadaña nace sobre una pequeña eminencia, independiente del P98 interior.
heights[1]=96.674-base
# Dos galerías observadas a izquierda y derecha de la espadaña.
def gallery(corners,z1,z2,plane,front,back,grid,gutter,white):
    def forward(x):
        return front[1]*x+front[0]
    def crown(u,v):return plane[0]+plane[1]*u+plane[2]*v
    def mapg(pt):
        u,d,h=pt
        return frame((u,d+forward(u),h-base))
    def b(x,X,y,Y,z,Z,color,kind='Piedra'):
        M.box(x,X,y,Y,z,Z,color,kind,mapg)
    def cc(p,q,r,tint,kind='Metal',res=6):M.cyl(p,q,r,tint,kind,res,mapper=mapg)
    l,r=grid
    # Espalda a la galería. El fondo se mantiene cerrado y en sombra.
    a,b0=corners[0]-.092,corners[-1]+.092
    if white:
        # Retranquear el plano de fondo. La pieza de relleno queda bajo
        # la barandilla y los vuelos cortos del alero.
        g=[(l,forward(l)-1.21),(r,forward(r)-1.21),(r,back),(l,back)]
        M.prism([(x,y,86.98-base)for x,y in g],[(x,y,crown(x,y)-.12-base)for x,y in g],cal)
        # Alero medido por los ecos de la banda izquierda.
        tab=[(l,forward(l)+.59),(r,forward(r)+.59),(r,back),(l,back)]
        roof=lambda u,v:crown(u,v)
        M.prism([(u,v,roof(u,v)-.208-base)for u,v in tab],[(u,v,roof(u,v)-.041-base)for u,v in tab],guia,'Teja')
        for s in np.linspace(l+.06,r-.06,36):
            d=forward(s)+.596
            M.cyl((s,d,roof(s,d)-.048-base),(s,back,roof(s,back)-.048-base),.084,col('97755b',M.r.uniform(.774,1.19)),'Teja',6)
        for s in np.linspace(l+.11,r-.17,13):
            b(s-.065,s+.065,-.29,.499,z2-.085,z2+.073,col('634a35'),'Madera')
        b(l,r,-.101,.206,z2-.098,z2+.112,madera,'Madera')
        # El cuadro claro con círculo pequeño del frente se reconoce en regidor.jpg.
        b(-3.78,-3.015,.031,.087,90.34,91.115,col('d8c6a9'))
        cc((-3.394,.082,90.74),(-3.394,.096,90.74),.251,col('9f8464'),'Piedra',24)
        cc((-3.394,.095,90.74),(-3.394,.106,90.74),.226,col('decaa8'),'Piedra',24)
        cc((-3.394,.092,90.74),(-3.394,.118,90.74),.028,metal)
    else:
        # Los macizos laterales acotan el vano real. La caída de cubierta
        # hacia la derecha se distingue en la ortofoto y tres alzados.
        top=lambda u,v:min(96.86,crown(u,v))
        for x,X,y,h in [(l,r,-.73,z2-.1),(l,a,.046,z2+.11),(b0,r,.051,z2+.11)]:
            p=[(x,forward(x)+y),(X,forward(X)+y),(X,back),(x,back)]
            M.prism([(u,v,86.73-base)for u,v in p],[(u,v,h-base)for u,v in p],arcilla,'Mampostería')
        ridge=[(x,forward(x),top(x,forward(x))) for x in np.linspace(l,r,19)]+[(r,back,top(r,back)),(l,back,top(l,back))]
        wall(M,frame,ridge,z2-.097,7,base,'a58e74',step=.287,rough=.063,estrecho=True)
        b(a-.28,b0+.18,-.171,.186,z2-.086,z2+.078,col('6b5543'),'Madera')
        cc((3.847,.119,z1-.343),(3.851,.107,96.44),.035,metal)
    b(l,r,-1.64,.046,86.68,z1,cal if white else col('a38d70'),'Piedra' if white else 'Mampostería')
    b(a,b0,-.669,-.634,z1,z2,col('332921'),'Madera')
    if white:
        b(a,b0,-.635,-.609,z1+.416,z1+1.276,col('705844'),'Madera')
        b(a,b0,-.602,-.556,z1+1.265,z1+1.361,madera,'Madera')
    for s in corners:
        b(s-.069,s+.069,-.143,.031,z1,z2,madera,'Madera')
        b(s-.141,s+.141,-.144,.035,z2-.226,z2-.115,luz,'Madera')
    b(a-.15,b0+.09,-.516,.183,z1-.103,z1+.05,madera,'Madera')
    for j in range(len(corners)-1):
        p,q=corners[j],corners[j+1]
        b(p,q,.021,.164,z1+.924,z1+1.002,luz,'Madera')
        count=round((q-p)/.139)
        for i in range(1,count):
            x=p+(q-p)*i/count
            b(x-.026,x+.026,.079,.153,z1+.025,z1+.971,col('57422f'),'Madera')
            b(x-.038,x+.038,.068,.158,z1+.23,z1+.585,col('624931'),'Madera')
    if gutter:
        for i in range(5):
            x=a+.12+(b0-a-.26)*i/4
            b(x-.066,x+.067,-.12,.189,z1-.318,z1-.08,col('684e3b'),'Madera')
gallery([-6.94,-4.056,-1.28],91.83,94.24,escala['faldon_izquierdo']['plano_uv_m'],(-3.982,.311),-7.89,(-7.496,-.784),True,True)
gallery([5.391,7.434],92.28,94.31,escala['faldon_derecho']['plano_uv_m'],(-6.619,.146),-7.72,(3.409,11.44),False,False)
# Vano superior de la espadaña y campanas. La altura corresponde únicamente al ensayo.
# El contorno de retornos de la coronación incluye el nido de la derecha.
# El apoyo de los fustes se sitúa aproximadamente 45 cm hacia la izquierda.
cx,cy=1.167,-5.028
high=obs['espadana']['z_m']['mediana']-base-3.908
def bell_frame(pt):
    u,v,z=pt
    # Dirección del perfil oblicuo de apoyos superiores sobre el tambor.
    a=.196
    return frame((cx+cos(a)*(u-cx)-sin(a)*(v-cy),cy+sin(a)*(u-cx)+cos(a)*(v-cy),z))
M.map=bell_frame
M.box(cx-1.08,cx+1.08,cy-.46,cy+.43,heights[1]-.23,high+.07,cal)
def bell_box(a,b,z,Z,tint):M.box(cx+a,cx+b,cy-.409,cy+.409,z,Z,tint)
bell_box(-1.41,1.41,high-.27,high+.022,arcilla)
bell_box(-1.34,1.34,high,high+.243,cal)
for d in [-1,1]:
    a=cx+d*.94
    pillar(a,cy,high+.22,high+3.26,.625,.726,cal)
    pillar(a,cy,high+.21,high+.79,.711,.871,guia)
    pillar(a,cy,high+3.081,high+3.264,.77,.898,cal2)
    M.cyl((a,cy+.356,high+.819),(a,cy+.356,high+3.019),.117,cal2,'Piedra',8)
for i in range(18):
    a=pi*i/18;b=pi*(i+1)/18
    w=high+2.368
    X,Y=[cx+.641*cos(t) for t in (a,b)]
    M.plate([(X,w+.641*sin(a)),(Y,w+.641*sin(b)),(Y,high+3.32),(X,high+3.32)],cy-.34,cy+.34,cal)
bell_box(-1.425,1.425,high+3.214,high+3.425,guia)
bell_box(-1.489,1.489,high+3.421,high+3.504,cal2)
for i in [-1,1]:
    M.plate([(cx+i*.56,high+3.49),(cx+i*1.436,high+3.49),(cx+i*1.287,high+3.819),(cx+i*.991,high+4.033)],cy-.362,cy+.36,cal)
M.cyl((cx,cy,high+3.463),(cx,cy,high+4.23),.293,cal,'Piedra',8,.112)
M.cyl((cx,cy,high+4.065),(cx,cy,high+6.001),.032,metal)
M.cyl((cx-.409,cy,high+5.565),(cx+.409,cy,high+5.565),.029,metal)
# Corona de nido que se distingue junto a la cruz en las fotografías.
for k in range(6):
    zz=high+3.782+k*.127
    rr=.427+sin(k*.59)*.196
    cen=cx+.642+.022*cos(3*k)
    M.cyl((cen,cy,zz),(cen+.012,cy,zz+.163),rr,col('3c3029',r.uniform(.66,1.08)),'Madera',13,rr*1.058)
    for i in range(11):
        a=tau*(i+r.uniform(.1,.82))/11
        b=a+1.54
        M.cyl((cen+rr*1.148*cos(a),cy+rr*1.21*sin(a),zz+.115),
              (cen+rr*1.275*cos(b),cy+rr*1.26*sin(b),zz+r.uniform(-.135,.24)),r.uniform(.011,.028),col('41362d',r.uniform(.59,1.471)),'Madera',4)
for w in [high+.31,high+1.579]:
    M.cyl((cx-.86,cy,w+.761),(cx+.86,cy,w+.761),.049,metal)
    M.cyl((cx,cy,w+.28),(cx,cy,w+.869),.281,col('594c38'),'Metal',14,.206)
    M.cyl((cx,cy,w+.084),(cx,cy,w+.31),.413,col('514839'),'Metal',14,.278)
    M.cyl((cx,cy,w+.056),(cx,cy,w+.11),.447,col('827152'),'Metal',14)
    M.sphere((cx,cy,w+.027),.061,metal,'Metal',6,4)
# El quiebro del tambor derecho aparece entero desde la plaza en 2025.
# Se conserva la arista del Catastro. La mampostería vista es ilustrativa y
# cubre el encuentro entre el soporte original y la coronación de ensayo.
from paño import Paño
pa=parts[539][1][0]
def muro_lateral(path,floor,top,kind):
    # Lechada más clara y regular junto a la bajante del alzado de 0540.
    # En el retorno y tangencia de 0539 se distinguen mampuestos irregulares.
    f=Paño(M,path)
    alba=(kind==0)
    color=col('a58568')if alba else col('90745b')
    f.bands(0,f.w,-.028,.011,floor,top,color,'Piedra' if alba else 'Mampostería')
    z=floor
    while top-z>.041:
        h=r.uniform(.288,.514)if alba else r.uniform(.176,.344)
        h=min(h,top-z)
        x=0
        while f.w-x>.075:
            X=min(f.w,x+r.uniform(.265,.841)if not alba else x+r.uniform(.364,.927))
            dz=min(.088,.232*(X-x))
            if alba:
                shape=[(x+.002,z+.002),(X-.002,z+.002),(X-.002,z+h-.004),(x+.002,z+h-.004)]
            else:
                shape=[(x+.004,z+.088*h),(X-dz,z+.024*h),(X-.005,z+.338*h),
                       (X-.004,z+.934*h),(x+dz,z+.98*h),(x+.003,z+.74*h)]
            M.plate(shape,.003,r.uniform(.013,.029)if alba else r.uniform(.022,.061),
                    scale(color,r.uniform(.786,1.112)if alba else r.uniform(.708,1.238)),'Piedra' if alba else 'Mampostería')
            x=X
        z+=h
    return f
q=parts[540][1][0]
side=muro_lateral([q[10],q[9]],78.445,87.783,0)
side.bands(0,side.w,-.021,.096,87.581,87.762,col('856448'))
side.bands(0,side.w,-.022,.088,78.451,79.136,col('8c6f54'))
side.bands(0,.347,-.012,.12,79.136,79.349,col('886b4c'))
muro_lateral([pa[9],pa[8]],78.46,86.51,1)
muro_lateral([pa[8],pa[7]],78.46,86.52,1)
f=muro_lateral([pa[10],pa[9]],78.46,86.47,1)
# Placa superior y pequeña flecha, visibles sin transcribir ningún anuncio.
M.box(.301,.632,.02,.082,83.37,84.249,col('ae9b7e'))
M.plate([(.039,80.966),(.618,80.966),(.795,81.122),(.618,81.266),(.039,81.266)],.025,.112,col('593e2c'),'Madera')
M.plate([(.058,80.991),(.604,80.991),(.749,81.122),(.604,81.241),(.058,81.241)],.105,.12,col('bd995c'),'Madera')
# Tramo de cable en el encuentro. Se interrumpe antes del vano sin medir.
M.pipe([(u,.151,h)for u,h in [(.008,85.274),(.42,85.206),(1.2,85.172),(2.015,85.241)]],.018,metal,res=7)
M.map=frame
# Superficie gris de referencia y cámara de lectura desde la plaza.
floor2025(s,light,(47,-20),43)
s.render.resolution_y=1180;s.render.resolution_x=1024
camera(s,light,(73.9,-27.2,base+1.65),frame((3.76,-.8,10.59)),31)
write(s,M,{'origen':'EPSG:25830 trasladado. Metros Blender, glTF (x,z,−y).','referencia':M.reference,'fachada':{'inicio':list(P),'fin':list(Q),'ancho_m':round(W,4),'z_local_m':round(base,4)},
    'sustituye_visual':[540],'sobre_parte':[539,542],'torreones':measures,'tambor_norte':'F0539-00-009. Paramento irregular y resalte de coronación por ecos del vuelo y tres vistas, sin perforaciones. Separación de los paños de 0540 y 0539.',
    'galerias':'Vigas y apoyos con lecturas 2016, 2018 y 2025, ver Castillo/control_camaras.json. Perspectivas aproximadas.',
    'perfil':'Castillo/control_niveles.json',
    'retranqueo':'Castillo/control_retranqueo.json',
    'resalte':'El resalte de la esquina sigue los dos retornos próximos a u=12,257 y u=12,354. Se ensaya un vuelo progresivo de hasta 0,267 m desde Z local 94,06 m, sin trasladar el apoyo catastral. Cota de campo pendiente.',
    'material':'Mampostería · Castillo_ensayo, UV en metros. Las superficies curvas se desarrollan en longitud de arco con una costura posterior. V de Blender igual a Z local − 79 m, V glTF igual a 1 − V de Blender.','cubiertas':obs,'control':'Coronación sobre banda exterior de cada torre y galerías con restricción de cubierta LiDAR 2025. El P98 interior se conserva como control. Sin cota de campo.',
    'estado':'Sustituye Parte_0540 solo en ensayo. Silueta, aleros, espadaña, huecos, balcones y detalles simplificados. Relieve aproximado del escudo. Paño auxiliar de 0542 superficial. Sin interiores.'})

# La prueba glTF utiliza colores de vértice, las texturas se calculan por motor.
for o in M.objs:aplicar(o)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
