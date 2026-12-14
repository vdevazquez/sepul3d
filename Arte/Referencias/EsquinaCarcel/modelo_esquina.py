"""Estudio local de la esquina de la Cárcel. No modifica las piezas de producción.
La incisión de las cifras es una aproximación gráfica trazada aquí, a mano.
Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda.
"""
from pathlib import Path
import math,sys,hashlib
out=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(out.parent/'Trigo7'))
from modelo import *
taller.root=out
# El norte verdadero se desvía unos 0,49 grados al este del norte de cuadrícula.
lat=41.297188
delta=-math.atan(math.tan(math.radians(-.749107))*math.sin(math.radians(lat)))
def meridiano(v):
    x,y,z=v
    return Vector((33.98+x*cos(delta)+y*sin(delta),-32.56-x*sin(delta)+y*cos(delta),85.927+z))
def reloj(M):
    ceniza=col('aaa18e');luz=col('c6bba3')
    # Soporte esviado, de sección ajustada al encuentro entre los dos muros.
    P=[(-.3,-.375),(-.287,-.39),(.293,-.39),(.3,-.382),(.3,.365),(.29,.387),(.114,.385),(-.102,.390),(-.295,.384),(-.300,.367)]
    M.plate(P,-.126,.074,ceniza,'Piedra',meridiano)
    M.plate([(x*.978,z*.985)for x,z in P],-.128,-.123,luz,'Piedra',meridiano)
    # Dos pequeños encuentros de fábrica y su apoyo continuo en la esquina DGC.
    M.plate([(-.263,-.372),(.252,-.377),(.264,.370),(-.267,.373)],.071,.153,esquina7,'Piedra',meridiano)
    # Radio, tonalidad, remate y estilo de la numeración son opciones de taller.
    def trazo(a,b,c,r=.0013):
        M.cyl((a[0],-.1282,a[1]),(b[0],-.1282,b[1]),r,c,'Piedra',4,mapper=meridiano)
    sur=col('83745d');gastado=col('ae9f85');suave=col('9d8e74')
    z0=.285
    rect=[(-.216,z0),(.216,z0),(.216,-.255),(-.216,-.255)]
    for j in range(4):trazo(rect[j],rect[(j+1)%4],gastado if j==3 else suave,.0016)
    # Líneas horarias sobre un cuadrante vertical meridional. La posición ideal
    # de la sombra puede diferir en campo a causa de la inclinación observada.
    def marca(h):
        ang=(h-12)*pi/12
        v=Vector((cos(math.radians(lat))*sin(ang),-cos(ang)))
        c0=Vector((0,z0))
        v/=max(abs(v.x)/.216,-v.y/.54)
        return c0,c0+v
    for j in range(1,24):
        h=6+j*.5
        a,b=marca(h)
        c=gastado if h<10 else (suave if j%2 else sur)
        v=(b-a).normalized()
        trazo((b-v*.019) if j%2 else a+v*.025,b,c,.0013 if j%2 else .00165)
    # Glifos originales sin textura. Biseles incompletos a poniente.
    dig={
    '0':[(.21,.04),(.05,.24),(.08,.72),(.32,.98),(.72,.99),(.91,.70),(.88,.25),(.67,.03),(.21,.04)],
    '1':[(.13,.77),(.53,.98),(.54,.035),(.84,.027)],
    '2':[(.023,.652),(.22,.931),(.63,.995),(.91,.83),(.89,.584),(.726,.398),(.105,.078),(.929,.084)],
    '3':[(.086,.951),(.864,.966),(.419,.577),(.73,.499),(.914,.35),(.78,.087),(.47,.017),(.11,.141)],
    '4':[(.733,.012),(.756,.969),(.074,.329),(.953,.328)],
    '5':[(.889,.951),(.13,.915),(.117,.594),(.556,.606),(.854,.48),(.873,.133),(.617,.045),(.15,.077)],
    '6':[(.788,.937),(.54,.955),(.144,.654),(.055,.237),(.314,.048),(.741,.06),(.921,.384),(.73,.542),(.12,.445)],
    '7':[(.11,.871),(.868,.93),(.232,.044)],
    '8':[(.160,.617),(.093,.805),(.421,.971),(.861,.822),(.799,.596),(.165,.348),(.164,.143),(.548,.046),(.817,.18),(.706,.379),(.160,.617)],
    '9':[(.213,.045),(.708,.254),(.928,.737),(.649,.96),(.211,.884),(.196,.588),(.501,.472),(.793,.557)]}
    centro={6:(-.253,.281),7:(-.254,.205),8:(-.254,.116),9:(-.254,-.034),10:(-.237,-.307),11:(-.122,-.31),12:(-.007,-.311),13:(.115,-.314),14:(.237,-.305),15:(.255,-.035),16:(.255,.118),17:(.254,.202),18:(.253,.282)}
    for h,(x,z) in centro.items():
        s=str(h if h<=12 else h-12)
        for j,k in enumerate(s):
            ancho=.049 if len(s)==2 else .044
            path=[(x+(j+.5-len(s)*.5)*.053+(u-.5)*ancho,z+(v-.5)*.073)for u,v in dig[k]]
            for a,b in zip(path[:-1],path[1:]):trazo(a,b,gastado if h<11 else sur,.00175)
    # Varilla de enero de 2026. 131 grados entre anclaje horizontal y tramo exterior.
    hierro=col('35353a')
    a=math.radians(49)
    def eje(s):return (0.,-.128-s*cos(a),z0-s*sin(a))
    M.cyl((0.,-.008,z0),eje(0),.0052,hierro,'Metal',10,mapper=meridiano)
    M.cyl(eje(-.002),eje(.368),.0052,hierro,'Metal',10,mapper=meridiano)
    M.cyl(eje(.363),eje(.373),.0108,hierro,'Metal',8,.012,meridiano)
    M.cyl(eje(.373),eje(.4),.0118,hierro,'Metal',8,.0015,meridiano)
def cornisa(M,F,p,integral=False):
    # Dejar continuidad con el canalón existente de 0542/31 al alcanzar el extremo oeste.
    W=F.W
    X=[0,.58,W];H=[87.96,87.809,87.800]
    if integral:X,H=[0,W],[87.96,87.800]
    for j in range(len(X)-1):
        u,v=X[j],X[j+1];hu,hv=H[j],H[j+1]
        for i,k,d,c in [(-.250,-.172,.128,esquina7),(-.171,-.094,.182,hueso),(-.094,-.032,.206,pardo)]:
            M.plate([(u,hu+i),(v,hv+i),(v,hv+k),(u,hu+k)],-d,.031,c,'Piedra',F)
        F.cyl((u,-.218,hu),(v,-.218,hv),.052,grafito,'Metal',9)
        if integral:continue
        N=round((v-u)/.191)
        for t in range(N):
            b=(t+.5)/N;x=u+(v-u)*b;z=hu+b*(hv-hu)
            F.cyl((x,.51,z+.234),(x,-.198,z+.021),.072,rango(M,tejado),'Teja',6)
    # Unión efectiva con los canales de Carcel y del Castillo auxiliar.
    # Los dos encuentros tienen ángulos distintos. El del reloj dobla la esquina.
    def canal(a,b,d,z):
        T=(b-a).normalized()
        return Vector((*(a+d*Vector((T.y,-T.x))),z))
    a=canal(p[31],p[32],-.217,87.961)
    b=F((0,-.218,H[0]))
    v=(p[30]-p[31]).normalized();w=(p[31]-p[32]).normalized()
    d=(b.x-a.x)*v.y-(b.y-a.y)*v.x
    q=d/(w.x*v.y-w.y*v.x)
    c=Vector((a.x+q*w.x,a.y+q*w.y,87.96))
    M.pipe([a,c,b],.052,grafito,'Metal',9)
    M.pipe([F((W,-.218,H[-1])),canal(p[30],p[29],.18,87.80)],.052,grafito,'Metal',9)
def remate(F,l,r,z,Z,d,c,tag='Piedra',flecha=.175):
    a=(l+r)/2;b=(r-l)/2
    pts=[(l,z),(r,z)]+[(a+b*cos(pi*j/16),Z-flecha+flecha*sin(pi*j/16))for j in range(17)]
    F.M.plate(pts,-d,-.025,c,tag,F)
def lateral(M,integral=False,caliza=False):
    p=contorno(542)
    F=Frente(M,p[31],p[30])
    W=F.W
    if caliza:
        # La piedra de campo se distingue del sillar del encuentro. El borde
        # inferior coincide con el anterior y la proyección se mantiene en su banda.
        F.box(.002,W-.004,-.047,.028,76.875,87.712,col('dfc9aa'),'Mampostería')
        # Mantener la semilla del resto de detalles del ejercicio anterior.
        base=Model('Fondo',(41,-33,80),'')
        modulado(Frente(base,p[31],p[30]),.014,W-.006,76.883,87.672,.317,piedra7)
        M.r.setstate(base.r.getstate())
    else:
        F.box(.002,W-.004,-.037,.028,76.875,87.697,junta7)
        modulado(F,.014,W-.006,76.883,87.672,.317,piedra7)
    for j in range(20):
        z=76.898+j*.532
        F.box(-.008,.263+.164*(j%2),-.074,-.028,z,z+.524,rango(M,esquina7))
    F.box(.012,6.331,-.079,-.027,76.882,77.799,dintel)
    F.box(.029,6.327,-.092,-.041,77.795,77.86,piedra7)
    cornisa(M,F,p,integral)
    F.tubo(6.330,77.282,87.807)
    farol(F,.19,81.224)
    # Placas sin texto, nombres ni publicidad. Parapeto y papelera pertenecen a otros lotes.
    remate(F,1.715,2.833,77.884,80.246,.077,col('b59c7c'),flecha=.486)
    remate(F,1.761,2.794,77.931,80.192,.091,hueso,flecha=.457)
    remate(F,1.791,2.771,79.782,80.151,.097,col('813e32'),'Madera',.352)
    F.box(2.40,2.676,-.101,-.087,78.857,79.315,col('54453c'),'Madera')
    F.box(3.338,5.437,-.081,-.037,78.258,79.578,pardo)
    F.box(3.376,5.401,-.09,-.075,78.303,79.528,hueso)
    F.box(3.855,4.84,-.093,-.082,78.977,79.391,col('7c9185'),'Madera')
    for x in [3.51,4.042,4.618]:
        F.box(x,x+.447,-.095,-.083,78.457,78.827,col('a5967b') if x<4.2 else col('707475'),'Madera')
    # Estudio de un hueco oscuro estrecho, sin atribuir función ni abrir tránsito.
    remate(F,3.966,4.456,79.735,80.941,.07,col('ae9175'),flecha=.278)
    remate(F,4.012,4.411,79.788,80.877,.086,col('675444'),'Madera',.248)
    remate(F,4.047,4.368,79.822,80.813,.094,col('352b25'),'Madera',.197)
    F.box(3.995,4.433,-.123,-.033,79.738,79.80,esquina7)
    # Elemento menudo y oscuro bajo la cornisa. Lectura parcial, sin perforación.
    F.box(3.088,3.273,-.076,-.033,87.207,87.408,col('6d665d'),'Metal')
    reloj(M)
def conjunto(integral=False,caliza=False):
    M=Model('Esquina_actual',(41,-33,80),'DGC 40227, PNOA 2025, B. Núñez González 02/07/2016 CC BY-SA 4.0. Observaciones de AARS y de la memoria BM 280/2025-99. Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda.')
    lateral(M,integral,caliza)
    # La semilla y el número de llamadas se conservan para no modificar el testero opuesto.
    reserva=Model('Reserva',(41,-33,80),'')
    trigo7(reserva)
    M.r.setstate(reserva.r.getstate())
    trigo8(M)
    return M
if __name__=='__main__':
    s,c=preparar_escena()
    M=conjunto()
    M.finish(c)
    sizes=M.export()
    meta=dict(sector='Encuentro del Trigo y España. Observación de 2026 del reloj solar, foto de dron sin fecha y control de 2016',
        sustituye_visual=[],sobre_parte=[542,747,748],frentes=['F0542-00-030','F0747-00-000','F0748-00-008'],
        referencia=M.reference,malla=sizes,sha256=hashlib.sha256((out/(M.name+'.glb')).read_bytes()).hexdigest(),
        uso='Prueba aislada con Geometria/Planeamiento/Castillo29. En esta vista se retiran Encuentro y Castillo, sin cambiar colisiones. Ningún hueco es transitable.',
        limites='Dron sin escala ni fecha de toma. Gnomon según la memoria. Reloj sin calibración horaria. Ver informe y fechas de los elementos.')
    (out/(M.name+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(M.name+'.blend')),compress=True)
