"""Estudio en Blender de Bajada de San Esteban y borde de la carretera. Uso exterior.
Mantiene el recinto sin abrir accesos falsos al paso inferior oculto por el pretil.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from paño import *
s,c,l=setup('Bajada de San Esteban · esquina con Los Fueros')
s.render.resolution_x=1440;s.render.resolution_y=900
M=Model('Bajada_ensayo',(-17,-34,78.05),
    'DGC INSPIRE Edificios y Direcciones 40227. Contraste de dos vistas exteriores de 13/04/2015 sin redistribución fotográfica. LiDAR de 2025. Sin validación en calle.')
roof=read(root/'Techos/Conexiones.json')['491']
study=read(root/'Techos/control_antepecho.json')
M.envelope(roof,roof['base'],col('c3b9ab'),col('985e45'))
r=M.r;B=M.box
def vary(c,v=.09):return scale(c,r.uniform(1-v,1+v))
wood=col('544337');rust=col('735a43');dark=col('4c3933');steel=col('71736d');rail=col('39373b')
stone=col('b3a38b');green=col('5a887d');cream=col('e8dfce');shale=col('b3aa99')
wall=col('cabb9f');cornice=col('735136')
def eave(f,h,n):
    f.bands(0,f.w,.012,.375,h-.163,h-.087,rust,'Madera')
    f.bands(0,f.w,.338,.427,h-.091,h+.015,col('965b44'),'Teja')
    for j in range(n):
        u=(j+.5)*f.w/n
        B(u-.056,u+.056,.03,.35,h-.27,h-.133,vary(cornice),'Madera')
    M.pipe([(x,.412,h-.045) for x in f.u],.056,steel,res=8)
def aging(f,x,X,h,H,tone,k):
    # Diferencias de acabado sin reproducción de manchas o trazados de una fotografía.
    for j in range(k):
        a,b=r.uniform(x,X-.131),r.uniform(h,H-.143)
        w=min(X-a,r.uniform(.22,.685));v=min(H-b,r.uniform(.229,.84));d=.035+r.uniform(.001,.009)
        q=[(a,b+v*.08),(a+.3*w,b),(a+.87*w,b+.12*v),(a+w,b+.72*v),(a+.69*w,b+v),(a+.13*w,b+.784*v)]
        M.plate(q,.031,d,vary(tone,.058))
# Número 4. El primer piso visible queda por encima del pretil. No se
# asigna puerta ni rasante al nivel oculto de llegada al túnel.
f=Paño(M,[parts[491][1][0][3],parts[491][1][0][2]])
W=f.w
f.bands(0,W,-.009,.035,74.51,86.126,cream)
eave(f,86.19,12)
for center,w,z,Z,sh in [(1.429,.884,83.895,85.395,(col('5e5853'),.04)),(3.964,1.083,83.569,85.572,(col('977752'),.053)),
             (1.491,1.053,81.224,83.132,None),(3.926,1.08,81.224,83.14,None),
             (2.43,1.052,78.649,80.616,None),(4.221,.616,79.371,80.516,(green,.66))]:
    f.entry(center-w/2,center+w/2,z,Z,cream,dark,.058,sh)
f.rail(3.382,4.545,83.507,.146,.847,1)
f.slab(.314,4.958,81.171,.674,'canes',wood,1)
f.slab(1.11,3.737,78.61,.457,'losa',shale,1)
# Tres barras vistas en 2015. Se apoyan en el pasamanos del vuelo, no se prolongan al muro.
for u,v,z0,vol in [(.314,.674,81.171,.462),(3.235,.674,81.171,.572),(1.11,.457,78.61,.466)]:
    z=z0+.918
    M.cyl((u,v-.01,z),(u,v+vol,z+.006),.013,rail,res=8)
# Cuerpo de un pequeño aplique entre ambas balconeras. No se enciende.
B(2.505,2.652,.027,.118,83.033,83.213,rail,'Metal')
M.cyl((2.579,.125,82.991),(2.579,.125,83.158),.055,col('b39b6c'),'Cristal',res=8,r2=.089)
M.cyl((2.579,.125,83.146),(2.579,.125,83.202),.108,rail,'Metal',res=8,r2=.064)
f.wire(80.969,.052)
f.wire(78.235,.137)
f.drain(W-.197,77.49,86.15,.402,'a49d90')
# El vuelo deja esta calle a la altura de la carretera. En estas condiciones
# la hipótesis del brazo y el farol invade el eje. Mostrar bajo petición en la
# fuente Blender, sin exportar, hasta disponer de una sección de la bajada.
layer=bpy.data.collections.new('03 · Farol bajo · cota de calle por medir')
s.collection.children.link(layer)
opt=Model('Farol de la bajada · posición por verificar',M.center,M.reference)
Paño(opt,[parts[491][1][0][3],parts[491][1][0][2]]).lamp(W-.365,78.281)
opt.finish(layer)
layer.hide_render=True;layer.hide_viewport=True
B(W-.448,W-.174,.047,.212,78.407,78.835,rail,'Metal')
B(W-1.796,W-1.583,.042,.193,77.951,78.287,col('c7c1af'),'Metal')
# N.º 2, alzado compuesto por siete lados entre medianera y escaleras.
xy=parts[492][1][0][4::-1]+parts[493][1][0][5:2:-1]
f=Paño(M,xy)
assert max(abs(u-v)for u,v in zip(f.u,study['abscisas_0492_0493_m']))<.00001
W=f.w
f.bands(0,W,-.023,.035,75.71,86.768,wall)
f.bands(0,W,-.005,.047,75.71,78.404,scale(wall,.812))
aging(f,.103,6.311,78.46,86.203,scale(wall,.879),90)
aging(f,4.51,13.18,78.416,82.428,scale(wall,.929),75)
aging(f,13.44,18.987,78.416,83.05,scale(wall,.877),30)
eave(f,86.839,24)
for x,w,z,Z,style in [
 (.982,1.197,84.423,86.061,'reja'),(3.307,.854,84.67,85.805,'cerrada'),
 (5.619,1.067,83.985,85.899,'ras'),(8.983,1.079,83.989,86.058,'ras'),
 (11.675,.965,85.074,85.86,'ventana'),(14.708,.852,84.744,85.536,'ventana'),(17.979,.563,84.693,85.277,'ventana'),
 (1.227,1.086,80.935,83.079,'turquesa'),(4.704,1.141,81.014,83.138,'parcial'),
 (8.461,1.135,81.911,83.295,'turquesa'),(11.016,1.031,81.927,83.382,'parcial'),
 (15.205,1.342,81.329,83.52,'hojas'),(17.309,.66,82.179,82.911,'reja'),
 (1.38,1.182,79.223,80.092,'ventana'),(4.118,.907,79.128,80.008,'reja'),
 (9.656,1.258,79.287,80.36,'ventana'),(15.229,.951,77.997,80.547,'puerta')]:
    a=x-w*.5;b=x+w*.5
    hue=(green,.034) if style=='turquesa' else (scale(green,1.182),.694) if style=='parcial' else (wood,.462) if style=='cerrada' else None
    f.entry(a,b,z,Z,vary(stone,.127),wood,.109,hue,style=='puerta')
    if style=='reja':f.grate(a,b,z,Z,.142,7)
    if style=='ras':f.rail(a-.041,b+.041,z-.01,.157,.835,1)
for left,right,z in [(.094,2.035,84.42),(.111,2.45,80.945),(3.819,5.691,81.)]:
    f.slab(left,right,z,.577,'losa',shale,1)
M.prism([(14.392,.058,83.64),(16.167,.058,83.64),(16.167,.762,83.49),(14.392,.762,83.49)],
        [(14.392,.058,83.701),(16.167,.058,83.701),(16.167,.762,83.553),(14.392,.762,83.553)],steel,'Metal')
# Cables de distribución en el encuentro entre los dos cuerpos.
for j,h in enumerate([80.692,80.76]):
    M.pipe([(u,.148+j*.053,h-.059*sin(pi*u/12.394)) for u in (0,3.392,7.764,12.326)]
      +[(12.364,.164+j*.046,83.761+j*.185),(12.48,.168+j*.046,83.843+j*.185),(14.614,.145+j*.046,83.829+j*.185),
        (17.189,.137+j*.046,83.89+j*.185),(W,.16+j*.05,83.884+j*.185)],.019,rail,res=6)
f.drain(6.197,77.99,86.848)
f.lamp(12.074,82.138)
B(18.878,19.112,.042,.221,83.488,83.937,col('888377'),'Metal')
# Señal de estacionamiento y papelera observadas junto al hueco inferior.
u=12.994;z=79.923
M.cyl((u,.03,z),(u,.149,z),.361,col('903635'),'Metal',26)
M.cyl((u,.143,z),(u,.154,z),.287,col('334864'),'Metal',26)
M.plate([(u-.25,z+.205),(u-.206,z+.248),(u+.25,z-.205),(u+.206,z-.248)],.153,.165,col('993335'),'Metal')
B(u-.35,u+.35,.067,.117,z-.699,z-.404,col('dcd5c6'),'Metal')
u=13.733
M.cyl((u,.184,78.374),(u,.184,78.944),.126,col('585956'),'Metal',12,.15)
for h in [78.517,78.867]:M.cyl((u,.184,h),(u,.184,h+.031),.151,rail,'Metal',12)
B(u-.067,u+.067,.054,.096,78.13,78.837,rail,'Metal')
# Acceso alto privado. La línea inclinada representa solo la envolvente.
# Los límites de la escalera se interrumpen en el extremo de la fachada.
edge=study['celdas_escalera_m']
h=81.254;Z=79.616;d=1.002
A=14.268;X=16.786;Y=edge[-1]
f.bands(A,X,.013,d+.034,h-.649,h,shale)
f.bands(A,X,.036,d+.049,h-.057,h+.017,vary(stone))
f.rail(A,X,h,d,.744)
B(A+.053,A+.174,.027,d-.027,h-.838,h-.621,wood,'Madera')
def rise(u):return h+(u-X)*(Z-h)/(Y-X)
for a,b in zip([X]+edge[1:-1],edge[1:]):
    M.plate([(a,rise(a)-.65),(b,rise(b)-.65),(b,rise(b)),(a,rise(a))],.011,d+.034,shale)
    M.plate([(a,rise(a)-.055),(b,rise(b)-.055),(b,rise(b)+.006),(a,rise(a)+.006)],.011,d+.041,stone)
    for off in [0,.743]:
        M.cyl((a,d,rise(a)+off),(b,d,rise(b)+off),.021,rail,res=6)
for j in range(13):
    a=X+(Y-X)*j/12
    M.cyl((a,d,rise(a)),(a,d,rise(a)+.748),.015,rail,res=5)
B(Y-.246,Y-.017,.018,d+.031,77.87,Z-.433,scale(stone,.83))
# Pretil verificado por ecos discontinuos y las dos vistas de 2015.
# Los últimos puntos hacia el túnel se omiten hasta disponer de una sección.
M.map=Vector
edges=study['trayectoria_muro']
def prism(a,b,base,top,tint):
    x=[a[0],a[1],b[1],b[0]]
    def layer(h):return [(u,v,z+h)for u,v,z in x]
    M.prism(layer(base),layer(top),tint)
def lerp(a,b,t):return [Vector(a[j]).lerp(Vector(b[j]),t)for j in range(2)]
for a,b in zip(edges,edges[1:]):
    def inward(t):
        m=[Vector(v) for v in t]
        return [m[0].lerp(m[1],.049),m[1].lerp(m[0],.049)]
    prism(inward(a),inward(b),-1.62,-.173,scale(shale,.86))
    n=round(math.dist(a[0],b[0])/.713)
    for k in range(n):
        p=lerp(a,b,k/n+.002/n);q=lerp(a,b,(k+1)/n-.002/n)
        prism(p,q,-.18,.002,vary(shale,.12))
        for j in range(3):
            prism(p,q,-.47-.288*j,-.188-.288*j,vary(stone,.127))
        # El aparejo es ilustrativo. Redondeo ligero de la albardilla.
        for face in [0,1]:
            M.cyl(p[face].lerp(p[1-face],.107)-Vector((0,0,.045)),q[face].lerp(q[1-face],.107)-Vector((0,0,.045)),.045,vary(shale),'Piedra',res=8)
floor2025(s,l,(-12,-34),35)
camera(s,l,(-9.629,-39.829,79.539),(-14.612,-33.925,81.723),15.5)
r1='Conjunto de tres plantas visibles. Puertas de balcón, persianas y reja. PB oculta en parte, tres ventanas bajas y acceso bajo el rellano.'
frames=[(491,2,'Dos vanos en cada una de las tres franjas visibles. Balcón corrido y dos balcones menores. Tres barras en pasamanos y aplique entre balconeras. Farol bajo observado, reservado en capa oculta hasta medir la rasante.'),
    (492,3,'Balcones de la medianera oeste y ventana baja.'),(492,2,'Balconera, respiradero alto, persiana y ventana inferior.'),
    (492,1,'Ventana baja, persianas verdes y balcón al ras del paño alto.'),(492,0,'Señal, papelera y extremo del rellano.'),
    (493,5,'Encuentro del rellano y esquina con el cuerpo del número 2.'),
    (493,4,'Acceso bajo el rellano y puerta alta con visera. Arranque de baranda y pequeña ventana alta.'),
    (493,3,'Encuentro de escalera alta y ventana enrejada. Ventanuco de bajo alero.')]
info={'origen':'UTM 30N ETRS89 trasladado. Metros Blender, glTF (x,z,−y).','referencia':M.reference,
    'sustituye_visual':[491],'sobre_parte':[492,493],'mobiliario':'mobiliario_bajada.json',
    'tramos':[dict(tramo=f'F{i:04d}-00-{j:03d}',alcance=a)for i,j,a in frames],
    'referencias_tecnicas':['Techos/control_conexiones.json','Techos/control_antepecho.json'],
    'farol_inferior':'Observado en 2015. Se conserva solo el anclaje en la exportación. Brazo y farol provisional en la colección 03 oculta de Bajada_ensayo.blend. Ver Techos/control_farol_previo.json.',
    'anclajes_0491':'Tres barras en pasamanos y un pequeño aplique central, observados el 13/04/2015. Posición y escala estimadas. El farol bajo sigue en la colección oculta.',
    'huecos_en_ensayo':23,'conjunto_0492_0493':r1,
    'limites':'Cotas ocultas junto al paso inferior, pretil discontinuo y grosor sin medir. Se ve la envolvente inclinada del acceso. Quedan sin resolver el número de peldaños, el túnel, el nivel bajo y la distribución de los huecos en el primer quiebro del n.º 2. Sin rótulos ni rostros.'}
write(s,M,info)
