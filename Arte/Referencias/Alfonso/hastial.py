"""Piel lateral en Alfonso VI 1. Conserva el cuerpo y el frontal de Alfonso, sin repetir su luminaria ni el número."""
from pathlib import Path
import sys,os,json
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
P=Path(os.getenv('PROYECTO_ALFONSO',str(D.parents[2])))
g=P/'Arte/Geometria'
sys.path.insert(0,str(g))
import taller
from paño import *
from Castillo.mamposteria import aplicar
from mathutils import Matrix

def frontal_lateral(nombre,centro):
    """Misma semilla en el estudio y en el volumen compuesto."""
    ref='DGC INSPIRE BU y AD 40227. Ficha PECH 572. LiDAR de agosto y septiembre de 2018 y septiembre de 2025. Ensayo exterior, sin foto ni interior.'
    M=Model(nombre,centro,ref)
    G=parts[556][1][0]
    f=Paño(M,[G[6],G[5],G[4]])
    W=f.w;w=f.u[1]; B=M.box
    # La directriz de 0556 cambia 0,08° a la altura de la cubierta vecina.
    A=Vector(G[6]);T=(Vector(G[5])-A).normalized()
    techo=read(g/'Techos/Conexiones.json')['556']['puntos']
    K=sorted([((Vector(v[:2])-A).dot(T),v[2])for v in techo if abs((Vector(v[:2])-A).dot(f.norm[0]))<.005])
    assert len(K)==5
    K[-1]=(W,K[-1][1]);K[-2]=(w,K[-2][1])
    def perfil(u):
        for (x,z),(X,Z)in zip(K,K[1:]):
            if u<=X+.00001:return z+(Z-z)*(u-x)/(X-x)
        return K[-1][1]
    muro=os.getenv('MATIZ_HASTIAL','dacfc7')
    sillar=col('b99081');junta=col(muro)
    metal=col('47433e');sombra=col('312d28');teja=col('8a5940')
    def variar(c,k=.12):return scale(c,M.r.uniform(1-k,1+k))
    for (x,z),(X,Z)in zip(K,K[1:]):
        h,H=(78.29,77.895) if x>=w-.005 else (74.85,74.85)
        M.plate([(x,h),(X,H),(X,Z-.055),(x,z-.055)],-.015,.041,junta,'Mampostería clara')
        d=.165+.021*x;Dmax=.165+.021*X
        # Remate lateral sin canes. El dibujo y el vuelo son estimados.
        M.prism([(x,.005,z-.11),(x,d,z-.10),(x,d,z+.014),(x,.005,z+.008)],
            [(X,.005,Z-.11),(X,Dmax,Z-.10),(X,Dmax,Z+.014),(X,.005,Z+.008)],teja,'Teja')
    # Cadenas en las dos aristas de la casa. La segunda asoma por encima del edificio de una sola planta.
    for u0,z0,se in [(.005,74.982,1),(W-.009,78.096,-1)]:
        j=0
        while z0<perfil(u0)-.16:
            z1=min(perfil(u0)-.108,z0+.64)
            u1=u0+se*(.315+.021*(j%3==0))
            B(min(u0,u1),max(u0,u1),.024,.081,z0,z1-.005,variar(sillar,.065))
            z0=z1;j+=1
    # Dos huecos pequeños sin acceso. El más bajo tiene reja.
    for u,z,Z,wid,n in [(4.065,76.435,77.48,.747,5),(4.268,84.462,84.912,.445,0)]:
        a,b=u-wid/2,u+wid/2
        trim=.161 if n else .12
        B(a-trim,b+trim,.033,.11,z-trim,Z+trim,sillar)
        B(a,b,.089,.115,z,Z,sombra,'Madera')
        if n:
            # Se distinguen una armadura en arco y una división central. El
            # número de piezas y las curvaturas de forja son una aproximación.
            reja=col('3f5352')
            r=.39*(b-a)
            for j in range(1,n+1):
                q=a+j*(b-a)/(n+1)
                if j==3:B(q-.016,q+.016,.127,.159,z-.01,Z+.01,reja,'Metal')
                else:M.cyl((q,.141,z),(q,.141,Z),.011,reja,'Metal',3)
            for h in [z+.11,Z-.117]:B(a-.03,b+.03,.133,.147,h-.012,h+.012,reja,'Metal')
            for lado in [-1,1]:
                pie=u+lado*r
                M.cyl((pie,.15,z),(pie,.15,Z-.31),.012,reja,'Metal',4)
                Pts=[(u+lado*r*cos(k*pi/8),.151,Z-.31+.196*sin(k*pi/8)) for k in range(5)]
                M.pipe(Pts,.012,reja,res=4)
                M.pipe([(u,.15,z+.291),(u+.076*lado,.15,z+.441),(u,.15,z+.581)],.009,reja,res=3)
    # Las cuatro persianas se representan cerradas sin convertirlas en accesos virtuales.
    bajos=[(2.453,.895),(6.032,.897)];altos=[(2.514,.89),(6.067,.875)]
    for huecos,z,Z in [(bajos,78.487,80.452),(altos,81.536,83.465)]:
        for u,wid in huecos:
            a,b=u-wid/2,u+wid/2
            tono=variar(sillar,.042)
            # Un recercado sin caras interiores. La persiana se lee sobre un fondo oscuro.
            B(a-.172,b+.172,.028,.114,z-.075,Z+.178,tono)
            B(a,b,.108,.118,z,Z,sombra,'Madera')
            B(a+.034,b-.034,.117,.127,z+.063,Z-.083,variar(col('906044'),.08),'Madera')
            for j in range(1,12):
                h=z+.063+j*(Z-z-.15)/12
                B(a+.034,b-.034,.125,.13,h,h+.0075,col('704a36'),'Madera')
    # Antepechos metálicos de líneas finas. La posición y el número de barrotes son orientativos.
    for x,X,z,v in [(1.006,7.039,78.487,.636),(1.289,3.598,81.536,.613),(4.816,7.108,81.536,.622)]:
        # Continua la huella de las tres plataformas. Conservar los extremos en sección cuadrada.
        B(x-.043,X+.043,.015,v+.038,z-.124,z-.024,col('918a83'))
        B(x-.011,X+.011,.015,v+.017,z-.024,z,col('aba297'))
        for h in [z+.025,z+.918]:
            B(x-.014,X+.014,v-.017,v+.017,h-.018,h+.017,metal,'Metal')
            for q in [x,X]:B(q-.015,q+.015,.034,v+.011,h-.016,h+.015,metal,'Metal')
        count=max(5,round((X-x)/.154))
        for j in range(count+1):
            q=x+(X-x)*j/count
            if j==0 or j==count:B(q-.019,q+.019,v-.014,v+.014,z,z+.918,metal,'Metal')
            else:M.cyl((q,v,z),(q,v,z+.918),.0115,metal,'Metal',3)
        f.bands(x-.019,X+.019,.024,v-.035,z-.173,z-.117,col('736f6b'))
        for xx in (x,X):
            for j in range(1,4):
                d=.05+(v-.045)*j/4
                M.cyl((xx,d,z),(xx,d,z+.918),.012,metal,'Metal',3)
            # Inclinación limitada por la lectura del testero. Seis diagonales
            # desde el plano sólido hasta la cabeza del montante de extremo.
            M.cyl((xx,.028,z+.51),(xx,v,z+.919),.016,metal,'Metal',4)
            M.cyl((xx,.029,z+.51),(xx,.073,z+.548),.031,metal,'Metal',4)
            M.cyl((xx,v-.015,z+.901),(xx,v+.074,z+.974),.013,metal,'Metal',4)
    # Tres indicios bajo la losa corrida. El plano no llega hasta el plano del lindero.
    apoyos=[1.27,2.84,6.90]
    for xx in apoyos:
        M.cyl((xx,.023,77.996),(xx-.019,.605,78.392),.015,metal,'Metal',4)
        M.cyl((xx,.024,77.996),(xx,.062,78.022),.034,metal,'Metal',4)
    # El cable entra en el muro sin prolongarlo por la cubierta contigua.
    M.pipe([(0,.029,78.58),(.15,.112,78.545),(.54,.105,78.49),(.85,.101,78.481),(1.2,.063,78.463)],.013,col('3b3836'),res=6)
    info=dict(origen='EPSG 25830. Metros sobre [437250,4572050,900]. Blender X,Y,Z y glTF X,Z,−Y.',
        referencia=ref,sustituye_visual=[],sobre_parte=[556],
        tramos=[dict(tramo='F0556-00-005',alcance='Hastial con ventana enrejada, dos balconeras por planta superior, vuelos separados arriba y compartido abajo. Respiradero bajo cumbrera.'),
                dict(tramo='F0556-00-004',alcance='Extremo de fábrica por encima del tejado de 0554. Sin huecos añadidos.')],
        aleros_uz_m=[[round(k,5),round(v,5)]for k,v in K],anchura_total_m=round(W,5),
        balcones=[[1.006,7.039,78.487,.636],[1.289,3.598,81.536,.613],[4.816,7.108,81.536,.622]],
        apoyos_corredor_u_m=apoyos,refuerzos_en_extremos=6,limites_hierro='Arco de reja y tornapuntas de lectura aproximada. Dos apoyos inferiores parcialmente ocultos. No se asignan marcas ni rótulos.',
        huecos_en_ensayo=6,colision='Cuerpo 0556 conservado. Sin planta interior accesible ni nueva colisión.',
        limites='Fecha de captura de la ficha sin confirmar. Hipótesis exterior. Persianas, rejillas, herraje, tamaño de piedra y tonos aproximados. La habitación del fondo, los rótulos y la carpintería no visible se excluyen. Verificar la permanencia de las tres plataformas.',
        compartido='Alfonso_ensayo mantiene el tejado, el farol de esquina y el número 1. El patio de 0554 conserva su propio cuerpo y la abertura queda por contrastar.')
    info['material']=dict(nombre='Mampostería clara · '+M.name,base=muro,control='Enrasada, periodo 3 m y 8 mm de relieve de luz. UV métricas continuas.',entorno='Ver Caliza/Enrasada.json y LEEME.md.')

    return M,info,A,T,f.norm[0]

def insertar(maestro,info):
    """Añadir a cada primitiva los índices del lateral, sin tocar el frente."""
    M,nuevo,A,T,N=frontal_lateral(maestro.name,maestro.center)
    if 'Mampostería clara' in maestro.mesh:
        raise ValueError('Este frontal ya tiene una primitiva de piedra clara.')
    for k,(v,q,c) in M.mesh.items():
        dest,faces,colors=maestro.mesh.setdefault(k,([],[],[]))
        n=len(dest)
        dest.extend(v)
        faces.extend([[x+n for x in cara]for cara in q])
        colors.extend(c)
    maestro.reference+=' '+nuevo['referencia']
    info['referencia']=maestro.reference
    info['tramos'].extend(nuevo['tramos'])
    info['huecos_en_ensayo']+=nuevo['huecos_en_ensayo']
    info['lateral']={k:v for k,v in nuevo.items() if k not in ('origen','tramos','sustituye_visual','sobre_parte','colision')}
    return A,T,N

def escribir(s,M,info,A,T,N):
    M.finish(bpy.data.collections['01 · Modelo provisional'])
    o=next(o for o in M.objs if ' · Mampostería clara' in o.name)
    # Fijar la misma referencia longitudinal y vertical en ambos tramos del testero.
    uv=o.data.uv_layers.active
    for face in o.data.polygons:
        if abs(Vector(face.normal.xy).dot(N))<.95:continue
        for j in face.loop_indices:
            p=o.data.vertices[o.data.loops[j].vertex_index].co+o.location
            u=(p.xy-A).dot(T)
            uv.data[j].uv=(u,p.z-80)
    o['coordenadas_mamposteria']='U proyectada sobre F0556/5, V igual a Z local menos 80 m. En glTF, 1 − V.'
    s['credito_Cobertura2']='Obra derivada de LiDAR-PNOA-cob2 2017 CC-BY 4.0 scne.es. Hoja norte, vuelos de 2018. Ver Docs/Fuentes.md.'
    info['malla']=M.export()
    aplicar(o,clara=True)
    (taller.root/(M.name+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(taller.root/(M.name+'.blend')),compress=True)

    if os.getenv('RENDER'):
        s.cycles.samples=int(os.getenv("MUESTRAS",4))
        s.render.resolution_percentage=int(os.getenv("PORCENTAJE",65))
        s.render.filepath=str(taller.root/'Capturas'/(M.name+'.png'))
        bpy.ops.render.render(write_still=True)

def finalizar(s,M,info):
    """Punto único de salida desde Geometria/modelo_alfonso.py."""
    A,T,N=insertar(M,info)
    escribir(s,M,info,A,T,N)

def lateral_aislado():
    """Reproduce la variante óptica, sin añadirla al catálogo de juego."""
    taller.root=Path(os.getenv('SALIDA_HASTIAL',str(D/'Control')))
    taller.root.mkdir(exist_ok=True,parents=True)
    s,c,l=setup('Alfonso VI · lateral sobre el patio')
    s.render.resolution_x=780
    s.render.resolution_y=1038
    M,info,A,T,N=frontal_lateral('Hastial',(20,79,80))
    floor2025(s,l,(20,79),18)
    lente=read(D/'Opticas.json')['Hastial']
    cam=camera(s,l,lente['posicion'],(19.855,79.035,80.057),lente['focal']*36/lente['ancho'])
    cam.data.sensor_fit='HORIZONTAL'
    cam.rotation_euler=Matrix(lente['base']).to_euler()
    escribir(s,M,info,A,T,N)

if __name__=='__main__':lateral_aislado()
