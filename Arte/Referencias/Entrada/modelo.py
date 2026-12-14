"""Fachadas al sur de Conde de Sepúlveda 5 y 7. Modelo propio de estudio en Blender.
Los vanos se replantean sobre la poligonal sin corregir el quiebro de la huella.
La nube determina la cubierta. La posición de los huecos es una lectura aproximada.
"""
from pathlib import Path
import os,sys,hashlib,json
sys.dont_write_bytecode=True
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parents[1]/'Geometria'))
import taller
from taller import *
from paño import Paño
from Castillo.mamposteria import aplicar
publicar=os.environ.get('NOMBRE_ENTRADA')=='Ladera_ensayo'
nombre='Ladera_ensayo' if publicar else 'Fachadas'
taller.root=aqui.parent if publicar else aqui
s,c,l=setup('Los Fueros · frente al pretil y la Bajada')
s.render.resolution_x=1440;s.render.resolution_y=810
referencia=('DGC 40227, geometría de partes 0488, 0489 y 0490. Vuelo PNOA-LiDAR de 13/09/2025, SCNE e ITACyL. '
'Lectura exterior de Sepúlveda, Segovia.jpg, Michael Jean, Commons, CC BY-SA 3.0. '
'https://commons.wikimedia.org/wiki/File:Sep%C3%BAlveda,_Segovia.jpg . '
'Interpretación de los alzados bajo CC BY-SA 3.0. https://creativecommons.org/licenses/by-sa/3.0/ . '
'Sin reproducción fotográfica. Contraste y limitaciones en Arte/Referencias/Entrada.')
M=Model(nombre,(-59,-45,80),referencia)
r=M.r
suelo=read(aqui.parents[1]/'Nube/suelo2025.json')
def piso(x,d=.05):
    X,Y,Z=M.map((x,d,0))
    i,j=(152.5-Y)*2,(152.5+X)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    if u+v<=1:return (1-u-v)*suelo[a][b]+u*suelo[a+1][b]+v*suelo[a][b+1]
    return (u+v-1)*suelo[a+1][b+1]+(1-u)*suelo[a][b+1]+(1-v)*suelo[a+1][b]
cub=read(aqui/'Cubiertas.json')['partes']
# Hierro de las balconadas, ocres de recercos y paños claros. Tonos interpretados, sin muestreo de imagen.
hierro=col('383433');plomo=col('757169');carbon=col('463936');tablero=col('77503a')
cristal=col('414951');madera=col('503831');teja=col('97634a')
rosado=col('ccaa8e');basamento=col('b4917c');filete=col('d7bb9f');losa=col('b89c84')
cal=col('dfc9aa');caliza=col('d4b99f');marfil=col('e3d5be');morta=col('b6a08b')
clara='Mampostería clara'
def azar(c,t=.06):return scale(c,r.uniform(1-t,1+t))
for k,q in cub.items():
    M.envelope(q,q['z_base_m'],{488:col('cbb79e'),489:col('c7af94'),490:col('c9af98')}[int(k)],col(q['tono']))
# Remates aislados con ecos repetidos y contraste en las ortofotos.
for k,q in cub.items():
    for n,rem in enumerate(q['remates']):
        origen=Vector(rem['centro'])
        t=Vector((.944,.330)) if k=='490' else Vector((1.,0.))
        v=Vector((-t.y,t.x))
        def coord(p):return Vector((*(origen+p[0]*t+p[1]*v),p[2]))
        a=rem['ancho_ensayo_m']/2;b=rem['fondo_ensayo_m']/2
        z=rem['z_cubierta'];Z=rem['z_cima']
        tono=azar(morta,.13)
        M.box(-a,a,-b,b,z-.45,Z-.192,tono,mapper=coord)
        M.box(-a-.021,a+.021,-b-.021,b+.021,Z-.261,Z-.18,azar(filete),mapper=coord)
        M.box(-a+.032,a-.032,-b+.032,b-.032,Z-.18,Z-.082,carbon,'Metal',coord)
        for x in (-a+.063,a-.063):
            for y in (-b+.063,b-.063):M.box(x-.042,x+.042,y-.042,y+.042,Z-.195,Z-.05,tono,mapper=coord)
        M.box(-a-.046,a+.046,-b-.046,b+.046,Z-.086,Z,azar(morta),mapper=coord)
def incorporar(i):
    indices={490:[7,6,5,4],488:[5,4],489:[5,4]}[i]
    return Paño(M,[parts[i][1][0][j]for j in indices])
# Cerrar el espacio entre planos sin omitir los quiebros de la huella.
def paño(f,a,b,z,Z,luces,tono,tag='Piedra'):
    cortes=sorted(set([a,b]+[v for L in luces for v in L[:2] if a<v<b]))
    for x,X in zip(cortes,cortes[1:]):
        excluir=sorted((h,H)for u,U,h,H,*_ in luces if u<(x+X)/2<U)
        base=z
        for h,H in excluir+[(Z,Z)]:
            if h>base+.001:f.bands(x,X,-.018,.108,base,h,tono,tag)
            base=H
def recerco(f,x,X,z,Z,g,alto,tono,umbral=True):
    # Jambas, dintel y vierteaguas con distintas profundidades.
    for u in [x-g,X]:
        f.bands(u,u+g,.028,.169,z,Z,azar(tono))
    f.bands(x-g,X+g,.031,.178,Z,Z+alto,azar(tono))
    if umbral:f.bands(x-g-.015,X+g+.015,.024,.207,z-.126,z,scale(tono,1.025))
def vidrio(f,x,X,z,Z,montantes=1,partes=2,reja=False):
    f.bands(x,X,.008,.043,z,Z,carbon,'Madera')
    f.bands(x+.03,X-.03,.039,.058,z+.025,Z-.025,azar(cristal,.15),'Cristal')
    for j in range(montantes+2):
        u=x+.029+j*(X-x-.058)/(montantes+1)
        f.bands(u-.027,u+.027,.052,.088,z,Z,madera,'Madera')
    for j in range(partes+1):
        h=z+.032+j*(Z-z-.064)/partes
        f.bands(x,X,.057,.092,h-.023,h+.023,tablero,'Madera')
    if reja:f.grate(x+.01,X-.01,z,Z,.124,max(3,round((X-x)/.147)))
def quicios(f,x,X,z,Z,tono):
    for a,b in [(x,x+.059),(X-.059,X)]:f.bands(a,b,.054,.126,z,Z,tono,'Madera')
    f.bands(x,X,.032,.126,Z-.055,Z,tono,'Madera')
def balcon(f,x,X,z,d,canes):
    f.bands(x-.042,X+.042,.02,d+.026,z-.14,z-.02,scale(losa,.95))
    f.bands(x-.064,X+.064,.016,d+.047,z-.052,z,scale(filete,.982))
    f.rail(x,X,z,d,.935,1)
    for j in range(canes):
        a=x+.174+(X-x-.348)*j/(canes-1)
        # Ménsula escalonada bajo el vuelo, sin calcar perfiles decorativos.
        M.box(a-.096,a+.096,.057,d-.078,z-.236,z-.121,azar(losa))
        M.box(a-.079,a+.079,.072,d*.69,z-.321,z-.226,azar(losa))
        M.box(a-.066,a+.066,.078,d*.44,z-.421,z-.301,azar(losa))
    for u in (x,X):M.sphere((u,d,z+.957),.047,hierro,'Metal',7,4)
def impostas(f,W):
    for altura,prof in [(81.06,.133),(84.52,.205)]:
        f.bands(0,W,.047,prof,altura,altura+.108,scale(losa,.948))
        f.bands(0,W,.044,prof+.018,altura+.108,altura+.167,filete)
    # Zócalo discontinuo a ambos lados del portón. El suelo se lee in situ en cada sillar.
    for a,b,h in [(0,11.,77.453),(14.735,W,78.04)]:
        n=round((b-a)/1.084)
        for j in range(n):
            x=a+j*(b-a)/n;X=x+(b-a)/n
            z0=min(piso(x),piso(X))-.23
            if z0>=h-.047: continue
            u=max(1,round((h-z0)/.51))
            for k in range(u):
                z=z0+(h-z0)*k/u
                f.bands(x+.005,X-.005,.056,.143,z,z+(h-z0)/u-.008,azar(basamento,.14))
        f.bands(a,b,.058,.178,h-.046,h+.087,filete)
def monolito(f):
    # Emblema de piedra con volumen y silueta, sin reconstruir armas, leyendas o signos.
    x=20.58
    f.bands(x-.653,x+.653,.068,.202,81.47,83.39,filete)
    f.bands(x-.553,x+.553,.19,.235,81.56,83.30,scale(caliza,1.04))
    cont=[(x-.276,82.82),(x+.276,82.82),(x+.248,82.39),(x+.122,82.20),(x,82.134),(x-.122,82.20),(x-.248,82.39)]
    M.plate(cont,.225,.305,azar(rosado))
    for signo in [-1,1]:
        M.pipe([(x+signo*u,.265,z)for u,z in [(.065,82.23),(.316,82.48),(.40,82.75),(.287,82.766)]],.043,losa,'Piedra',7)
        M.pipe([(x+signo*u,.279,z)for u,z in [(.09,82.81),(.201,82.99),(.398,83.132),(.49,83.121)]],.046,losa,'Piedra',7)
    f.bands(x-.176,x+.176,.232,.305,82.812,82.945,rosado)
def alero(f,i):
    # Aristas de contacto tomadas de la envolvente de teja. En /4 el retorno
    # final se remata antes del lindero de 0491.
    q=cub[str(i)]
    cubierta=[Vector(p)for p in q['puntos']]
    w=f.u[2] if i==490 else f.w
    line=[]
    for a,b in zip(f.u,f.u[1:]):
        if a>=w:continue
        A=f.map((a,0,0)).xy;B=f.map((b,0,0)).xy
        for v in cubierta:
            x=(v.xy-A).dot((B-A).normalized())
            if -.0005<=x<=b-a+.0005 and (v.xy-(A+x*(B-A).normalized())).length<.0005:
                line.append((round(x+a,4),v.z))
    line=sorted(set(line))
    assert abs(line[0][0])<.001 and abs(line[-1][0]-w)<.001
    d=.575 if i==490 else .18
    y={490:89.77,488:84.157,489:84.074}[i]
    H=y-.12
    def extremo(x):return y+(.05*x/w if i==490 else 0.)
    for (a,h),(b,k) in zip(line,line[1:]):
        if b-a<.001:continue
        # Teja continua hasta el borde. La coronación de fábrica se cierra en la cara interior.
        v=[(a,0,h),(b,0,k),(b,d,extremo(b)),(a,d,extremo(a))]
        M.prism([(x,y,z-.11)for x,y,z in v],v,azar(teja),'Teja')
        M.prism([(x,y,H-.312)for x,y,z in v],[(x,y,z-.099)for x,y,z in v],caliza)
        f.bands(a,b,.009,d+.015,H-.252,H-.139,filete)
        f.bands(a,b,.014,d-.032,H-.351,H-.261,losa)
        M.cyl((a,d,extremo(a)-.055),(b,d,extremo(b)-.055),.065,plomo,'Metal',8)
    n=round(w/.308)
    for j in range(n):
        a=(j+.5)*w/n
        M.cyl((a,d-.112,extremo(a)-.038),(a,d+.04,extremo(a)-.038),.046,azar(teja,.17),'Teja',6)
def frente490():
    f=incorporar(490)
    w=f.u[2]
    luces=[
      (2.37,2.82,78.85,79.39,'bajo'),(4.48,5.08,78.59,79.50,'bajo'),(7.18,7.86,78.79,79.78,'bajo'),
      (11.19,14.49,75.84,79.18,'porton'),(18.39,19.09,79.10,80.01,'bajo'),(22.97,23.67,78.57,79.48,'bajo'),
      (27.49,28.19,78.57,79.48,'bajo'),
      (2.69,3.36,82.41,83.39,'medio'),(7.28,8.33,81.37,83.48,'medio'),(12.72,13.87,81.44,83.48,'balcon'),
      (17.49,18.57,81.45,83.49,'medio'),(22.83,23.92,81.46,83.51,'medio'),
      (2.56,3.31,85.8,87.,'alto'),(7.3,8.35,84.84,86.72,'antepecho'),
      (12.5,13.96,84.92,87.41,'balcon'),(17.27,18.66,84.93,87.43,'balcon'),
      (22.77,23.85,84.95,86.84,'antepecho'),(28.19,28.97,86.26,87.63,'alto')]
    paño(f,0,w,75.27,89.40,luces,cal,clara)
    # La cara de retorno ya coincide con la extrusión. Se mantienen sus sillares de esquina.
    for x,X,z,Z,t in luces:
        if t=='porton':
            recerco(f,x,X,z,Z,.222,.323,rosado,False)
            for j in range(9):
                u=x-.217+(X-x+.434)*j/9
                f.bands(u+.004,u+(X-x+.434)/9-.004,.144,.191,Z,Z+.314,azar(rosado,.11))
            f.bands(x,X,.012,.048,z,Z,carbon,'Madera')
            for j in range(24):
                u=x+.025+(X-x-.05)*j/23
                f.bands(u-.017,u+.017,.046,.082,z,Z,scale(hierro,1.33),'Metal')
            for u in [x+.046,x+(X-x)*.625,X-.046]:
                f.bands(u-.037,u+.037,.042,.125,z,Z,hierro,'Metal')
            for h in [76.77,77.63,78.02,78.96]:
                f.bands(x,X,.05,.107,h,h+.064,scale(plomo,.813),'Metal')
        else:
            recerco(f,x,X,z,Z,.162 if t=='bajo' else .204,.231 if t=='bajo' else .279,rosado,t!='balcon')
            vidrio(f,x,X,z,Z,1,3 if Z-z>1.56 else 2,reja=t=='bajo')
            if t=='antepecho':balcon(f,x-.216,X+.216,z,.298,2)
    balcon(f,11.438,15.274,81.432,.817,4)
    balcon(f,11.68,19.375,84.91,.958,6)
    monolito(f)
    impostas(f,w)
    for j in range(26):
        z=77.99+.423*j
        g=.331 if j%2 else .517
        for a,b in [(w-g,w),(w,w+.78-g)]:f.bands(a,b,.038,.129,z,z+.412,azar(rosado,.105))
    f.lamp(10.12,80.11)
    # Una segunda luz junto al retorno de levante se lee en V21 y en el catálogo.
    f.lamp(w-.473,79.88)
    # Terminar contra la propia fábrica antes de la medianera con la Bajada.
    cable=[(.084,.06,81.113)]
    fin=f.w-.29
    for x in [.084,3.,6.,9.,f.u[1],15.,19.,24.,w,fin]:
        cable.append((x,.169,81.113-.082*sin(pi*x/fin)))
    cable.append((fin,-.019,81.113))
    M.pipe(cable,.014,col('383434'),res=6)
    alero(f,490)
    return luces
def frente488():
    f=incorporar(488)
    luces=[(2.32,3.17,73.87,76.19,'puerta'),(3.55,4.48,73.87,76.23,'puerta'),(1.12,2.12,77.67,80.02,'balcon'),(1.,2.01,81.08,83.27,'balcon')]
    paño(f,0,f.w,73.49,83.934,luces,col('cbbea4'))
    for x,X,z,Z,t in luces:
        recerco(f,x,X,z,Z,.102,.137,col('b3997c'),False)
        vidrio(f,x,X,z,Z,1,2)
        quicios(f,x,X,z,Z,madera)
    f.bands(2.344,3.146,.074,.102,73.89,74.773,tablero,'Madera')
    f.bands(3.582,4.462,.074,.102,73.89,74.965,col('405b50'),'Madera')
    f.bands(1.07,1.954,.071,.104,81.099,83.161,col('647063'),'Madera')
    f.slab(.345,3.246,77.651,.556,'metal',plomo)
    f.slab(.314,4.302,81.067,.683,'metal',hierro)
    f.bands(0,f.w,.046,.128,77.45,77.526,scale(caliza,.81))
    alero(f,488)
    return luces
def frente489():
    f=incorporar(489)
    luces=[(4.58,7.32,73.89,76.75,'porton'),(.93,1.64,78.78,79.53,'medio'),(5.55,6.72,78.04,80.30,'balcon'),
           (.89,1.75,82.10,83.08,'alto'),(5.51,6.68,81.20,83.16,'balcon')]
    paño(f,0,f.w,73.49,83.823,luces,col('cbb99c'))
    for x,X,z,Z,t in luces:
        if t=='porton':
            recerco(f,x,X,z,Z,.274,.23,marfil,False)
            f.bands(x,X,.042,.106,z,Z,col('dcd3c4'),'Madera')
            quicios(f,x,X,z,Z,marfil)
            for a in [X-.85,X-.437]:
                for b in [74.33,74.79,75.25,75.71,76.17]:
                    f.bands(a,a+.319,.087,.121,b,b+.353,carbon,'Cristal')
            continue
        recerco(f,x,X,z,Z,.121,.159,caliza,t!='balcon')
        vidrio(f,x,X,z,Z,1,2)
        quicios(f,x,X,z,Z,madera)
    for j in range(12):
        h=78.04+j*.181
        f.bands(5.59,6.67,.071,.112,h,h+.169,azar(col('bbab9a'),.043),'Madera')
    f.slab(3.131,8.552,78.011,.685,'canes',madera,1)
    f.slab(3.085,8.531,81.191,.603,'metal',hierro,1)
    f.bands(0,f.w,.049,.148,77.514,77.626,losa)
    alero(f,489)
    return luces
luces={490:frente490(),488:frente488(),489:frente489()}
floor2025(s,l,(-58,-42),34)
cam=camera(s,l,(-21,-79,84),(-42,-46,83),40)
cam.name='Giro al final de la Bajada'
M.finish(c)
sizes=M.export()
o=next(o for o in M.objs if o.name.endswith(' · '+clara))
aplicar(o,clara=True)
for node in o.data.materials[0].node_tree.nodes:
    if node.type=='TEX_IMAGE':
        assert node.image.packed_file
        node.image.filepath='//'+os.path.relpath(aqui.parents[1]/'Luz/Caliza',taller.root).replace(os.sep,'/')+'/'+Path(node.image.filepath).name
info=dict(origen='EPSG 25830. E−437250,N−4572050,H−900. Blender X este, Y norte y Z altura. GLB (X,Z,−Y).',
    referencia=referencia,sustituye_visual=[488,489,490],sobre_parte=[],malla=sizes,
    tramos=[
       dict(tramo='F0488-00-004',alcance='Dos huecos bajos y un balcón por nivel. Sin rótulos ni señalización comercial.'),
       dict(tramo='F0489-00-004',alcance='Un portón y dos parejas de vanos con balcón en los pisos altos.'),
       dict(tramo='F0490-00-006',alcance='Tres huecos bajos, dos en planta intermedia y dos en la superior. Portón entre ambas caras y aplique.'),
       dict(tramo='F0490-00-005',alcance='Portón compartido, tres ventanas bajas y otras siete sobre ellas. Dos balconadas, antepecho, luz y relieve indicativo.'),
       dict(tramo='F0490-00-004',alcance='Retorno de fábrica y esquina en piedra. Sin huecos confirmados.')],
    colision='Sin alterar las huellas DGC. No se materializa el portón interpuesto entre las alas 0488 y 0489.',
    vanos_por_parte={k:len(v)for k,v in luces.items()},
    limite='Cruces de rasante e impostas, carpinterías, luces, vuelos, relieve, colores y despieces aproximados. No se han medido en calle. Referencias fotográficas anteriores al vuelo. Caras no cotejadas sin completar.')
(taller.root/(nombre+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(aqui/'Vanos.json').write_text(json.dumps(luces,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
bpy.ops.object.select_all(action='DESELECT')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(taller.root/(nombre+'.blend')),compress=True)
