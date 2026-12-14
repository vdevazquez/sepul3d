"""Hipótesis 2026. Revisar conjuntamente el número 9, su retorno y el enlace a la muralla.
Reutiliza los sólidos de 2025 de la primera versión y mantiene el ensayo aislado de 0813.
"""
import sys,os,hashlib,runpy,json,math
from pathlib import Path
out=Path(__file__).resolve().parent
g=out.parents[1]
sys.path.insert(0,str(g))
sys.dont_write_bytecode=True
import bpy,taller
from taller import col,scale,Vector,Model,setup,camera,floor2025
from paño import Paño
from Castillo.mamposteria import aplicar
from Planeamiento.barbacana1 import detalle
from Barbacana.lectura import reports
leer=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
q=leer(g/'Techos/control_remate.json')
A=Vector(q['origen']);T=Vector(q['tangente']);N=Vector(q['interior'])
U=q['salto_ensayado_u']
P=A+T*U
ref='Dirección General del Catastro 40227, uso derivado sin carácter oficial. Observación exterior 13 y 14/04/2015. LiDAR PNOA 13/09/2025. Contraste de las vistas de Alejandro Blanco y Guillermo Herrero del recorrido del 26/09/2026. Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda. Las fotos se consultan por separado. Sin redistribución ni textura fotográfica.'
iron=col('353437');stone=col('c5ae94');orange=col('b19879');plaster=col('d8cbb5');tile=col('8b5947');galv=col('686968')
def renderizar(s,m,info,destino,nombre):
    m.reference=ref
    m.name=nombre.split("_")[0]+"_ensayo"
    m.finish(bpy.data.collections['01 · Modelo provisional'])
    if nombre.startswith('Remate'):
        info['uv_muro']=uv_muralla(m)
    m.name=nombre
    taller.root=destino
    try:stats=m.export()
    finally:taller.root=g
    for o in m.objs:
        if o.name.endswith(' · Mampostería'):aplicar(o)
    info.update(malla=stats,referencia=m.reference,version='B9',sha256_variante=sha(destino/(nombre+'.glb')))
    (destino/(nombre+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(destino/(nombre+'.blend')),compress=True)
def numero(m,n,x,h,prof=.125):
    # Cifras propias dibujadas a trazos. No reproducen la tipografía.
    trazos={'1':[(-.29,.19),(.06,.50),(.06,-.5),(-.19,-.5),(.28,-.5)],
        '2':[(-.33,.29),(-.21,.48),(.17,.5),(.33,.31),(.31,.11),(-.33,-.43),(-.33,-.5),(.32,-.5)],
        '0':[(-.28,.34),(-.14,.49),(.14,.49),(.28,.34),(.28,-.32),(.12,-.5),(-.12,-.5),(-.28,-.32),(-.28,.34)],
        '5':[(.28,.48),(-.22,.48),(-.27,.027),(.08,.066),(.27,-.12),(.27,-.29),(.13,-.48),(-.10,-.48),(-.30,-.37)],
        '8':[(-.13,.008),(-.27,.20),(-.20,.406),(0,.5),(.20,.406),(.27,.20),(.13,.008),(-.13,.008),(-.31,-.18),(-.25,-.393),(0,-.5),(.25,-.393),(.31,-.18),(.13,.008)],
        '9':[(.26,.11),(.04,-.018),(-.15,-.006),(-.28,.119),(-.28,.31),(-.15,.46),(.07,.48),(.26,.32),(.26,-.11),(.14,-.37),(-.045,-.50),(-.20,-.472)]}
    width=.098 if n>=10 else .069
    m.box(x-width-.007,x+width+.007,prof-.029,prof+.002,h-.086,h+.086,col('766753'))
    m.box(x-width,x+width,prof+.001,prof+.009,h-.078,h+.079,col('e9e3d3'))
    for k,c in enumerate(str(n)):
        dx=(k-.5*(len(str(n))-1))*.075
        linea=trazos[c][:3] if c=='1' else trazos[c]
        m.pipe([(x+dx+.087*a,prof+.01,h+.105*b)for a,b in linea],.0048,col('273447'),'Metal',res=4)
        if c=='1':m.cyl((x+dx-.017,prof+.01,h-.0525),(x+dx+.024,prof+.01,h-.0525),.0048,col('273447'),'Metal',res=4)
def coord(n):
    g0=reports[n];a,b=Vector(g0['desde']),Vector(g0['hasta'])
    t=(b-a).normalized();w=Vector((t.y,-t.x));z=g0['rasante_a_40cm_m'][1]
    def local(p):return Vector((*(a+t*p[0]+w*p[1]),p[2]+z))
    return local
class Control(Model):
    def clave(self):
        if getattr(self.map,'__name__','')=='front':
            return self.map.__globals__.get('num')
    def prism(self,P,Q,color,tag='Piedra',mapper=None):
        # El sólido y el faldón de 0584 se crean en envelope independientemente.
        # Se reubica solo la piel a lo largo de sus dos partes catastrales.
        if self.clave()==9:return
        if self.clave()==5 and color==col('d8bb7e'):color=col('d9d1be')
        return super().prism(P,Q,color,tag,mapper)
    def box(self,x0,x1,d0,d1,z0,z1,color,tag='Piedra',mapper=None):
        if self.clave()==12:
            if d0==.026 and d1==.043:return
            if d0 in (.086,.103) and x0<3.1 and z0>4.4:return
        return super().box(x0,x1,d0,d1,z0,z1,color,tag,mapper)
def balcon9(m):
    # La esquina visible se produce en el salto del faldón alto dentro de la 0585.
    # El quiebro de 0,07 grados con 0584 se conserva explícitamente.
    f=Paño(m,[P,A,reports[9]['hasta']]);B=m.box
    h0,h1,h2=83.551236,84.039373,83.9816
    for i,(u0,u1,z0,z1) in enumerate(zip(f.u,f.u[1:],[h0,h1],[h1,h2])):
        m.plate([(u0,75.45),(u1,75.45),(u1,z1-.08),(u0,z0-.08)],-.022,.029,plaster)
        m.plate([(u0,z0-.159),(u1,z1-.159),(u1,z1-.053),(u0,z0-.053)],.022,.25,col('8b7054'),'Madera')
        m.cyl((u0,.24,z0-.077),(u1,.24,z1-.077),.061,galv,res=8)
        n=round((u1-u0)/.238)
        for k in range(n):
            u=u0+(u1-u0)*(k+.5)/n;z=z0+(z1-z0)*(k+.5)/n
            m.cyl((u,-.03,z-.018),(u,.215,z-.065),.056,scale(tile,m.r.uniform(.83,1.28)),'Teja',res=5,r2=.061)
    f.bands(0,f.w,-.01,.036,75.51,76.47,col('b6a78e'))
    for j in range(19):
        w=.29+.146*(j%2)
        B(0,w,.023,.059,76.056+.39*j,76.442+.39*j,scale(stone,m.r.uniform(.77,1.16)))
    # Dos portales y cinco huecos superiores visibles en la fuente de abril de 2015.
    # En la de 2026 se ve además un eje con balcón y una ventana al fondo.
    wood=col('464541');dark=col('373438')
    f.entry(4.05-.775,4.05+.775,75.89,78.546,stone,wood,.19,solid=True)
    f.entry(7.95-.9,7.95+.9,75.95,78.528,stone,wood,.20,solid=True)
    numero(m,9,7.95,78.627,.137)
    for x,w,z,Z in [(4.05,1.12,79.26,81.46),(7.95,.857,80.26,81.45),(2.53,.81,82.96,83.417),
                    (4.1,1.08,81.99,83.54),(7.95,.85,82.69,83.497),(12.22,1.09,79.34,81.46),(12.22,.88,81.98,83.50)]:
        f.entry(x-w*.5,x+w*.5,z,Z,scale(stone,1.075),dark,.151)
    f.slab(3.11,4.99,79.261,.564,'losa',stone,1)
    f.rail(3.527,4.673,82.00,.162,h=.728)
    f.slab(11.364,13.076,79.34,.465,'losa',stone,1)
    # Herrajes y canalizaciones. Se termina en las paredes, sin añadir tendidos aéreos no medidos.
    B(8.632,8.81,.051,.186,79.003,79.331,col('999486'),'Metal')
    m.pipe([(8.718,.14,78.665),(8.718,.145,79.415),(8.67,.151,81.58),(8.32,.154,81.78)],.014,galv,res=5)
    f.wire(81.777,.106,.135)
    # La toma reciente solo acredita el cable del extremo de la esquina.
    # Se interrumpe en el haz continuo antes del primer balcón de la fachada.
    m.pipe([(0,.032,82.175),(.114,.10,82.24),(.478,.16,82.04),(.522,.135,81.772)],.0105,iron,res=5)
    return f.w
def doce(m):
    m.map=coord(12);B=m.box;W=reports[12]['ancho_m']
    B(0,W,.018,.048,-.68,2.905,col('cdc2a4'),'Mampostería')
    # Una placa sobre la segunda puerta, una caja junto al cambio de material y otra junto a la ventana.
    numero(m,12,3.46,2.457,.127)
    B(5.013,5.215,.02,.154,3.322,3.615,col('bbb7aa'),'Metal')
    m.pipe([(5.134,.168,3.332),(5.134,.154,5.829),(5.22,.152,6.067),(6.67,.171,6.067)],.021,iron,res=6)
    # El haz de conductores discurre por encima de ambos dinteles. El pequeño
    # soporte de cuatro aisladores es transversal a la fachada, junto al farol.
    m.pipe([(.099,.163,6.005),(1.31,.144,6.082),(3.1,.145,6.049),(5.18,.140,6.079),(6.74,.139,6.119)],.011,iron,res=5)
    for j in range(4):
        h=5.693+.084*j
        m.cyl((.063,.096,h),(.063,.218,h),.024,col('827368'),res=6)
    B(.043,.083,.019,.122,5.63,6.012,iron,'Metal')
    for j in range(5):
        v=.133+j*.128
        m.cyl((.074,v,6.625),(.074,v,6.721),.035,col('776451'),res=6)
    B(.040,.103,.067,.753,6.559,6.629,iron,'Metal')
    B(.002,.178,.005,.093,6.481,6.677,iron,'Metal')
    # Tablero inclinado sin rótulo comercial. No se atribuye un negocio vigente.
    m.plate([(1.62,3.098),(3.1,3.098),(3.1,3.397),(1.62,3.397)],.038,.067,col('6c4825'),'Madera',
            mapper=lambda p:coord(12)((p[0],p[1]+1.47*(p[2]-3.098),p[2])))
    # Detalle del umbral existente. Puertas opacas en el ensayo, sin mostrar interiores.
    for x,h,w in [(1.59,2.28,1.13),(3.46,2.37,1.39)]:
        for a in [h-.81,h-.59]:
            B(x-w*.452,x+w*.452,.117,.139,a,a+.034,col('493327'),'Madera')
        for t in [-1,1]:B(x+t*w*.22-.025,x+t*w*.22+.025,.117,.138,.147,h-.116,col('44312a'),'Madera')
        B(x-.22,x-.183,.132,.159,1.03,1.093,col('88724c'),'Metal')
    for i in range(6):
        h=.187+i*.428
        B(0,.33+.137*(i%2),.032,.094,h,h+.419,scale(stone,m.r.uniform(.82,1.02)))
    # Brazo de la luminaria ya presente.
    m.pipe([(.199,.185,4.414),(.199,.308,4.427),(.199,.555,4.618)],.023,iron,res=6)
def resto(m):
    for n,x,z in [(5,6.516,2.641),(8,6.53,2.75),(10,8.14,3.031)]:
        m.map=coord(n)
        numero(m,n,x,z,.137 if n!=5 else .059)
    m.map=coord(10);B=m.box
    # Dintel curvo y dinteles de huecos medios de Barbacana 10. Friso y motivo central simplificado.
    for x in [2.04,5.07,8.14,11.24,14.21,17.42]:
        u=x
        B(u-.714,u+.714,.048,.149,6.509,6.757,scale(stone,1.025))
        for j in range(4):
            a=math.tau*j/4
            m.cyl((u+.022*math.cos(a),.155,6.631+.022*math.sin(a)),(u+.074*math.cos(a),.155,6.631+.074*math.sin(a)),.014,orange,'Piedra',res=4,r2=.022)
    for x in [2.04,14.21]:
        for j in range(4):
            z=.28+j*.43
            for k in [-.263,.263]:
                B(x+k-.173,x+k+.173,.111,.137,z,z+.30,col('4c3529'),'Madera')
    for x,h in [(7.16,3.376),(9.36,3.305)]:
        m.pipe([(x,.145,h+.123),(x-.024,.169,h),(x-.067,.169,h-.142),(x-.086,.174,h-.306)],.013,iron,res=5)
def barbacana(destino,nombre):
    old=taller.write;cls=taller.Model;captured=[]
    try:
        taller.Model=Control;taller.write=lambda s,m,i:captured.append((s,m,i))
        data=runpy.run_path(str(g/'Barbacana/Control.py'))
    finally:taller.write=old;taller.Model=cls
    s,m,info=captured[0]
    f1=detalle(m,data)
    width=balcon9(m);doce(m);resto(m)
    info.update(detalle_F0538=f1,sobre_parte=[810,585],huecos_en_ensayo=106,
        ancho_conjunto_9_m=round(width,5),longitud_0585_m=U,numero_placa=[5,8,9,10,12],
        detalle='La esquina en 0585 es el comienzo del alzado. Dos vanos altos adicionales al fondo. Aunque hay una placa sobre el acceso de 10, su cifra se lee por la dirección y no por la foto.',
        limites='Sin reconstruir el nivel bajo detrás de los viandantes, la franja de 0813 sin vista o un posible nuevo cajero en 0810. Lecturas de 2015, PECH de 2016 y contraste parcial de 2026. Se conserva el cierre opaco. No validar comercios.')
    s.name='Barbacana · contraste de septiembre'
    renderizar(s,m,info,destino,nombre)

def uv_muralla(m):
    v=leer(out/'Junta.json')['espacio']
    T=Vector((*v['T'],0));O=Vector((*v['O'],0));N=Vector((*v['N'],0))
    obj=next(o for o in m.objs if o.name.endswith(' · Mampostería'))
    mesh=obj.data
    uv=mesh.uv_layers.active
    n=0
    for f in mesh.polygons:
        for j in f.loop_indices:
            q=mesh.vertices[mesh.loops[j].vertex_index].co+obj.location-O
            if abs(f.normal.z)>.49:coord=(q.dot(T),q.dot(N))
            else:coord=(q.dot(T) if abs(f.normal.dot(N))>.33 else q.dot(N),q.z)
            uv.data[j].uv=coord;n+=1
    return dict(origen=list(O),eje=list(T),unidad='m',esquinas=n,
                proyeccion='U de Borde y Z local en la cara exterior. En los retornos se usa la profundidad W.')
def piel(m):
    r=leer(out/'Junta.json')
    for p in (g.parent/'Nube/Borde.json',g.parent/'Nube/suelo2025.json',g.parent/'Nube/bajo0585.json',g.parent/'Precision/Barbacana/roturas.json'):
        assert sha(p)==r['sha256'][p.name],p.name
    N=Vector((*r['espacio']['N'],0))
    xyz=[Vector(v)for v in r['puntos']]
    p,f,c=m.mesh['Mampostería']
    j0=len(p);j1=j0+len(xyz)
    for s0 in [-r['salida_m'],r['entrada_m']]:
        for v in xyz:
            p.append(v+s0*N-m.center)
            t=max(0.,min(1.,(v.z-77.6)/1.22))
            c.append(scale(col('b4ad9f'),.836+.164*t))
    for fila in r['caras']:
        f.append([j0+i for i in fila])
        f.append([j1+i for i in fila[::-1]])
    for a,b in r['bordes']:f.append([j0+a,j0+b,j1+b,j1+a])
    return dict(fuente='Barbacana/Nueve/Junta.json',sha256=sha(out/'Junta.json'),salida_m=r['salida_m'],**r['contacto'])

def remate(destino,nombre):
    """Mantiene los tres sólidos de control. La piel del paño largo se dibuja en balcon9."""
    s,c,l=setup('Barbacana · extremo de 0585')
    s.render.resolution_x=1440;s.render.resolution_y=900
    data=leer(g/'Techos/Remate.json')['585']
    m=Model('Remate_ensayo',(11.,51.,76.),ref);B=m.box
    cap=col('b3ac9f');muro=col('b4ad9f');wood=col('444039')
    crema=col('cebfa9')
    for piece in data['panos']:
        wall,top={'alero':(plaster,col('896653')),'bajo':(crema,col('8f6552')),'muro':(muro,cap)}[piece['id']]
        m.envelope(piece,data['base'],wall,top)
    def world(u,w):return A+T*u+N*w
    def mapear(t):return Vector((*world(*t[:2]),t[2]))
    def pendiente(nombre):return lambda u,w:sum(i*j for i,j in zip(q[nombre]['coeficientes'],(1,u,w)))
    Z=pendiente('bajo');zh=pendiente('alero')
    c0,c1=q['paramento']['coeficientes'];W=lambda u:c0+c1*u
    a,b=q['plataforma']['coeficientes'];H=lambda u:a+b*u
    # La pared continúa al fondo, parcialmente oculta tras la fábrica retranqueada.
    f=Paño(m,[world(U,W(U)),P]);d=f.w
    B(.0,d,-.021,.022,78.398,83.477,plaster)
    for j in range(12):
        e=.23+.143*(j%2)
        B(d-e,d+.008,.018,.056,78.772+j*.39,79.158+j*.39,scale(stone,m.r.uniform(.75,1.14)))
    # Dos huecos comprobables, de forma y retranqueo todavía aproximados.
    x=d-.872
    f.entry(x-.274,x+.274,79.903,80.749,stone,wood,.124)
    f.grate(x-.286,x+.286,79.906,80.754,d=.148,n=4)
    x=d-.954
    f.entry(x-.178,x+.178,82.185,82.67,stone,wood,.114)
    m.pipe([(d-.419,.172,83.52),(d-.419,.138,83.173),(d-.561,.104,83.098),(d-.625,.095,82.99),
            (d-.625,.111,81.24),(d-.248,.126,79.264),(d-.165,.123,78.834),(d-.165,.125,78.565)],
            .046,col('858985'),res=8)
    for x,z in [(d-.625,82.892),(d-.625,81.29),(d-.23,79.168)]:
        B(x-.058,x+.058,.025,.164,z-.012,z+.012,iron,'Metal')
    m.pipe([(.00,.142,81.46),(.63,.143,81.455),(d,.143,81.486),(d+.136,.039,81.535),(d+.136,-.084,81.777)],.013,iron,res=6)
    # La teja continúa hasta donde la banda se esconde en el plano de fondo.
    m.map=mapear
    m.cyl((U+.14,-.24,zh(U,0)-.071),(U+.14,W(U),zh(U,W(U))-.08),.059,col('5f6262'),res=8)
    for i in range(9):
        w=-.131+.17*i
        m.cyl((U-.38,w,zh(U-.38,w)-.004),(U+.121,w,zh(U+.121,w)-.043),.062,scale(tile,m.r.uniform(.77,1.08)),'Teja',res=7,r2=.071)
    # Conducto visible con remate. La altura se deduce solo de la relación con la ventana.
    h=zh(U-.37,.248)
    m.cyl((U-.37,.248,h-.133),(U-.37,.248,h+.717),.078,galv,res=10)
    m.cyl((U-.37,.248,h+.706),(U-.37,.248,h+.754),.12,iron,res=10,r2=.103)
    m.cyl((U-.37,.248,h+.764),(U-.37,.248,h+.845),.123,galv,res=10,r2=.087)
    # Solo el inicio del nivel bajo presenta acceso contrastado. No se abre el interior.
    f=Paño(m,[world(8.768,0),P])
    x=8.768-4.78
    f.entry(x-.46,x+.46,75.943,78.068,col('af9779'),col('544538'),.122,solid=True)
    for i in range(5):
        j=U+.194+.113*(i%2)
        B(8.768-j,8.768-U,.012,.063,76.442+i*.396,76.833+i*.396,scale(orange,m.r.uniform(.85,1.11)))
    m.pipe([(f.w-.23,.114,78.458),(f.w-.23,.086,78.206),(f.w-.289,.083,77.744)],.015,iron,res=6)
    m.map=mapear
    # El faldón bajo tiene observaciones 2025 hasta u=8,83 m. La colocación de la teja es ilustrativa.
    for j in range(27):
        u=U+.108+(9.201-U-.216)*j/26
        wmax=W(u)-.074
        for k in range(4):
            w0=-.119+k*(wmax+.119)/4
            w1=w0+(wmax+.119)/4+.022
            tint=scale(col('805a4b') if u<=5.86 else col('705c4e'),m.r.uniform(.63,1.25))
            m.cyl((u,w0,Z(u,w0)-.021),(u,w1,Z(u,w1)-.021),.06,tint,'Teja',7,r2=.048)
    # El paño superior se mantiene en su contorno observado y no recibe merlones supuestos.
    def frente(e):
        u,v=U+.002,9.237
        return [(u,W(u)+e,Z(u,W(u))-.118),(v,W(v)+e,Z(v,W(v))-.118),(v,W(v)+e,H(v)-.016),(u,W(u)+e,H(u)-.016)]
    m.prism(frente(-.024),frente(.024),muro,'Mampostería')
    # Cerrar el retorno de la 0585 sobre la misma arista y cotas de su envolvente.
    # El cambio tonal inferior conserva el límite del faldón bajo como provisional.
    cara=next(p for p in data['panos']if p['id']=='muro')
    ext=sorted((Vector(v)for v in cara['puntos']if (Vector(v[:2])-A).dot(T)>9.23),key=lambda p:(Vector(p[:2])-A).dot(N))
    assert len(ext)==2
    cerca,lejos=ext
    f=Paño(m,[lejos[:2],cerca[:2]])
    m.plate([(0,78.298),(f.w+.014,78.298),(f.w+.014,cerca.z-.018),(0,lejos.z-.018)],-.014,.022,muro,'Mampostería')
    # La piel adicional solo queda en las caras rocosas más verticales, sin suponer drenajes.
    franja=piel(m)
    floor2025(s,l,(11,51),9)
    camera(s,l,(17.9,45.4,77.8),(10.1,52.9,80.53),25)
    info={'origen':'ETRS89 UTM 30N trasladado. Metros Blender, glTF (x,z,−y).','referencia':m.reference,
        'contacto_visual':franja,'sustituye_visual':[585],'sobre_parte':[],'control':'Techos/control_remate.json',
        'tramos':[{'tramo':'F0585-00-005','alcance':'Faldón bajo de teja, acceso y fábrica retranqueada. El retorno del número 9 en 0585 tiene dos vanos observables, uno con reja. El paño de calle sigue en 0584.'}],
        'colision':'Huella DGC cerrada sin acceso interior ni mobiliario exento. Vértices y perímetro sin cambios.',
        'limites':'Contraste del 26/09/2026 con el arranque septentrional. Sin determinar final de la roca, despiece, alturas precisas, fondo de huecos ni estado de la base oculta. La cubierta y el límite entre los tramos deben comprobarse en calle. La última coronación no tiene resaltes recreados.'}
    renderizar(s,m,info,destino,nombre)
if __name__=='__main__':
    barbacana(out,'Barbacana_estudio')
    remate(out,'Remate_estudio')
