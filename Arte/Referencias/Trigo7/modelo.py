"""Paños exteriores aislados. No guarda ni modifica el montaje ni añade colisión.
Blender 4.3.2. La colección 03 conserva aparte la lectura parcial de Trigo 7.
"""
from pathlib import Path
import sys
carpeta=Path(__file__).resolve().parent
sys.path.insert(0,str(carpeta.parent))
from taller_plaza import *
taller.root=carpeta
piedra7=col('d7c5aa')
junta7=col('ccbb9f')
esquina7=col('d9c29f')
cal8=col('cdb8a2')
roble=col('5c4532')
pardo=col('927962')
tejado=col('996554')
revoque=col('cab399')
grafito=col('524e49')
oscuro=col('322b27')
hueso=col('e8d6b7')
def rango(M,c,lo=.926,hi=1.054):return scale(c,M.r.uniform(lo,hi))
def modulado(F,a,b,h,H,prom,color):
    z=h
    while z<H:
        Z=min(H,z+prom*F.M.r.uniform(.835,1.29))
        if H-Z<.134:Z=H
        x=a
        while x<b:
            X=min(b,x+F.M.r.uniform(.282,.764))
            if b-X<.138:X=b
            s=F.M.r.uniform(.012,.035)
            # Modulación gráfica de la piedra. No son juntas levantadas.
            perfil=[(x+.003,z+s),(x+s,z+.003),(X-s,z+.004),(X-.002,z+s),
                 (X-.002,Z-s),(X-s,Z-.002),(x+s,Z-.002),(x+.003,Z-s)]
            F.M.plate(perfil,-F.M.r.uniform(.042,.051),-.022,rango(F.M,color,.833,1.062),'Piedra',F)
            x=X
        z=Z
def farol(F,x,h):
    F.box(x-.066,x+.067,-.163,-.043,h-.259,h+.062,metal,'Metal')
    F.cyl((x,-.128,h),(x,-.879,h+.008),.019,metal,'Metal',8)
    for k in (-1,1):
        for z in [h-.187,h-.024]:
            F.cyl((x+k*.041,-.159,z),(x+k*.041,-.177,z),.014,grafito,'Metal',6)
    F.pipe([(x,-.16,h-.194),(x,-.18,h-.257),(x,-.236,h-.304),(x,-.308,h-.287),(x,-.324,h-.238),(x,-.306,h-.212)],.012,metal,'Metal',6)
    F.pipe([(x,-.16,h-.179),(x,-.431,h),(x,-.82,h),(x,-.873,h+.075)],.013,metal,'Metal',6)
    F.pipe([(x,-.819,h),(x,-.775,h-.054),(x,-.729,h-.063),(x,-.71,h-.035),(x,-.739,h-.019)],.011,metal,'Metal',6)
    z=h+.43
    def anillo(w,h):return [(x+u*w,-.874+v*w,z+h)for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    F.M.prism(anillo(.103,-.24),anillo(.191,.126),col('e6e2d4'),'Cristal',F)
    for q,r in zip(anillo(.104,-.245),anillo(.192,.128)):F.cyl(q,r,.013,metal,'Metal',6)
    for a,b,w,W,k in [(-.385,-.252,.046,.128,metal),(-.251,-.216,.127,.13,forja),(.116,.155,.216,.213,forja),(.155,.291,.211,.054,metal),(.291,.302,.058,.053,grafito)]:
        F.M.prism(anillo(w,a),anillo(W,b),k,'Metal',F)
    F.cyl((x,-.874,z+.283),(x,-.874,z+.375),.027,metal,'Metal',8,.011)
    F.M.sphere((x,-.874,z+.361),.027,metal,'Metal',6,3,F)
def trigo7(M):
    p=contorno(542)
    F=Frente(M,p[31],p[30]);W=F.W
    # Del alero medido (centro y extremo SO) al arranque del lienzo de España.
    # En el tramo de sombra láser se une el vuelo de ambos aleros por interpolación.
    h=87.964
    b=5.102
    bajo=87.43
    F.box(.002,b,-.037,.028,76.875,h-.144,junta7)
    modulado(F,.014,b,76.883,h-.168,.317,piedra7)
    M.plate([(b,76.875),(W-.004,76.875),(W-.004,bajo-.151),(b,h-.144)],-.037,.022,junta7,'Piedra',F)
    modulado(F,b,W-.006,76.883,bajo-.168,.317,piedra7)
    for j in range(20):
        z=76.898+j*.532
        F.box(-.008,.263+.164*(j%2),-.074,-.028,z,z+.524,rango(M,esquina7))
    # Resalte de piedra en el quiebro sobre la papelera de la esquina.
    F.box(-.162,.184,-.159,.062,85.544,86.171,esquina7)
    F.box(-.171,.191,-.17,.065,85.517,85.555,hueso)
    F.box(.012,3.126,-.079,-.027,76.882,77.799,dintel)
    F.box(.029,3.117,-.092,-.041,77.795,77.86,piedra7)
    for u,v,hu,hv in [(0,b,h,h),(b,W,h,bajo)]:
        for i,j,d,k in [(-.27,-.192,.128,esquina7),(-.19,-.107,.182,hueso),(-.107,-.045,.206,pardo)]:
            M.plate([(u,hu+i),(v,hv+i),(v,hv+j),(u,hu+j)],-d,.031,k,'Piedra',F)
        F.cyl((u,-.218,hu-.013),(v,-.218,hv-.013),.052,grafito,'Metal',9)
        N=round((v-u)/.191)
        for j in range(N):
            t=(j+.5)/N;x=u+(v-u)*t;z=hu+t*(hv-hu)
            F.cyl((x,.51,z+.145),(x,-.198,z),.072,rango(M,tejado),'Teja',6)
    F.tubo(3.127,77.102,h)
    farol(F,.163,81.224)
    # Placa neutra, sin letras, logotipos o anuncios.
    F.box(1.502,2.088,-.078,-.044,78.507,80.286,hueso)
    F.box(1.527,2.064,-.09,-.076,78.687,80.226,revoque)
    F.box(1.527,2.064,-.091,-.076,78.516,78.698,sombra)
    F.pipe([(3.178,-.081,86.717),(4.457,-.086,86.339),(W,-.108,86.144)],.012,metal,'Metal',6)
def portal(M):
    """Silueta propia de lectura más incierta. Escala y despiece NO levantados."""
    p=contorno(542)
    F=Frente(M,p[31],p[30])
    c=5.444
    z=F.suelo(c,-.11)
    # Posición longitudinal por proyección del punto de entrada, sin apertura real.
    F.box(c-.696,c+.696,-.095,-.032,z-.269,80.402,col('a48969'))
    F.box(c-.543,c+.543,-.107,-.062,z-.186,80.253,oscuro,'Madera')
    F.box(c-.485,c+.485,-.118,-.09,z+.047,80.191,roble,'Madera')
    F.box(c-.541,c+.541,-.126,-.105,z-.154,z+.091,pardo)
    # Vuelta del pequeño elemento en vuelo bajo la barandilla.
    F.box(c-.756,c+.756,-.189,-.036,80.384,80.502,pardo,'Madera')
    M.prism([(c-.789,-.095,80.478),(c+.789,-.095,80.478),(c+.789,-.532,80.278),(c-.789,-.532,80.278)],
            [(c-.789,-.095,80.546),(c+.789,-.095,80.546),(c+.789,-.532,80.344),(c-.789,-.532,80.344)],
            roble,'Madera',F)
    for x in [c-.641,c+.641]:
        F.cyl((x,-.09,79.983),(x,-.483,80.304),.024,metal,'Metal',6)
    # Solo se restituyen la barandilla y el frente en sombra. Sin carpinterías inferidas.
    F.box(c-.53,c+.53,-.093,-.035,81.698,83.543,dintel)
    F.box(c-.421,c+.421,-.103,-.061,81.705,83.447,oscuro,'Madera')
    F.box(c-.912,c+.912,-.617,-.048,81.563,81.678,pardo)
    F.box(c-.975,c+.975,-.655,-.048,81.672,81.72,esquina7)
    F.reja(c-.899,c+.899,-.589,81.719,.927,False)
    for x in [c-.899,c+.899]:
        for z in [81.768,82.646]:F.cyl((x,-.583,z),(x,-.054,z),.015,metal,'Metal',6)
        for j in range(4):
            y=-.086-.132*j
            F.cyl((x,y,81.76),(x,y,82.64),.012,forja,'Metal',6)
def trigo8(M):
    F=Frente(M,contorno(747)[1],contorno(748)[8])
    W=F.W
    # El testero conserva la huella y la cumbrera del estudio Esquina25.
    F.box(.006,W-.008,-.049,.011,73.595,85.198,cal8)
    F.box(.011,4.538,-.058,-.014,73.597,77.915,col('ac9b88'))
    F.box(.013,4.521,-.097,-.039,77.919,78.092,pardo)
    for j in range(10):
        z=78.077+j*.455
        F.box(.008,.44+.267*(j%2),-.083,-.048,z,z+.452,rango(M,dintel,.91,1.041))
    for j in range(13):
        z=78.128+j*.536
        for k in range(5):
            u=M.r.uniform(.33,4.81)
            F.box(u,u+M.r.uniform(.183,.377),-.056,-.036,z,z+M.r.uniform(.123,.281),rango(M,cal8,.878,.977))
    # La parte de la derecha y el semisótano no aparecen completos en la observación.
    F.vano(1.661,1.021,79.421,81.487,'doble',revoque)
    F.vano(2.824,1.034,82.775,84.867,'doble',revoque)
    F.box(4.344,5.189,-.111,-.048,80.458,81.565,revoque)
    F.box(4.421,5.102,-.131,-.073,80.524,81.478,oscuro,'Madera')
    F.box(4.45,5.079,-.147,-.092,80.566,81.444,col('384342'),'Cristal')
    F.box(4.731,4.762,-.166,-.089,80.566,81.444,grafito,'Metal')
    # Balcón bajo. Tres ménsulas claras distinguibles. No se repiten en el paño oculto.
    z=79.424
    F.box(.599,3.676,-.583,-.056,z-.143,z-.024,pardo)
    F.box(.543,3.743,-.641,-.043,z-.069,z+.001,grafito,'Metal')
    for u in [.957,2.037,3.104]:
        M.plate([(u-.124,z-.331),(u+.092,z-.331),(u+.128,z-.119),(u-.109,z-.119)],-.515,-.068,rango(M,esquina7),'Piedra',F)
        F.box(u-.132,u+.127,-.32,-.069,z-.371,z-.288,piedra7)
    F.reja(.571,3.699,-.614,z,1.064,True)
    # Voladizo corrido alto, restituido hasta el último grupo de ecos.
    z2=82.797
    F.box(.133,7.833,-.883,-.047,z2-.104,z2+.004,roble,'Madera')
    F.box(.11,7.859,-.922,-.06,z2-.042,z2+.037,pardo,'Madera')
    F.reja(.148,7.816,-.87,z2,.966,True)
    for x in [.531,1.851,3.171]:F.box(x-.092,x+.092,-.812,-.063,z2-.262,z2-.088,roble,'Madera')
    for a,b,v,h,U in [(.571,3.699,-.614,z,1.064),(.148,7.816,-.87,z2,.966)]:
        for x in [a,b]:
            for Z in [h+.037,h+U]:F.cyl((x,v,Z),(x,-.059,Z),.014,metal,'Metal',6)
            for k in range(1,round(abs(v)/.144)):
                q=v*k/round(abs(v)/.144)
                F.cyl((x,q,h+.036),(x,q,h+U),.013,metal,'Metal',5)
    for z in [82.068,82.183]:
        F.pipe([(.003,-.12,z),(1.471,-.139,z-.034),(4.471,-.156,z-.165)],.017,metal,'Metal',6)
    F.pipe([(.94,-.117,78.05),(1.879,-.147,77.867),(4.611,-.091,77.691)],.012,metal,'Metal',6)
    F.pipe([(1.896,-.193,77.875),(1.932,-.151,77.588),(1.807,-.192,76.96),(1.875,-.105,76.514)],.014,metal,'Metal',6)
    for z in [84.986,85.042]:F.box(.021,4.579,-.075,-.018,z,z+.031,pardo)
    F.alero(85.385,.181)
    # Unir el faldón ya existente al vuelo. El paso de la hilada es de representación.
    def tabla(h):
        return [(u,y,h+dz) for u,y,dz in [(.008,.248,.082),(W-.008,.248,.082),(W-.008,-.218,0),(.008,-.218,0)]]
    M.prism(tabla(85.329),tabla(85.373),tejado,'Teja',F)
    n=round(W/.194)
    for j in range(n):
        x=W*(j+.5)/n
        F.cyl((x,.249,85.455),(x,-.214,85.373),.069,rango(M,tejado),'Teja',6)
    for j in range(19):
        x=.176+j*.482
        F.box(x-.053,x+.053,-.251,-.036,85.113,85.245,roble,'Madera')
def preparar_escena():
    s,c,l=setup('Plazas · paños de estudio en el giro de los números 7 y 8')
    floor2025(s,l,(42,-33),22)
    s.render.resolution_x=1440;s.render.resolution_y=810
    for titulo,o,m,lente in [('Vuelta de Trigo 8',(38.872,-38.766,79.127),(45.03,-35.87,81.272),23.8),
                         ('Portal lateral',(42.359,-35.77,79.167),(37.773,-29.812,81.883),24.38),
                         ('Hacia Plaza de España',(37.94,-37.32,79.1772),(40.393,-34.16,80.258),19.045)]:
        ac=camera(s,l,o,m,lente);ac.name=titulo
    return s,c
if __name__=='__main__':
    s,c=preparar_escena()
    autor=('DGC 40227, vuelo PNOA 13/09/2025. Interpretación sobre foto de B. Núñez González '+
         '02/07/2016 CC BY-SA 4.0, ver Referencias/Fotografias.csv. Contraste externo DGC y PECH de hechos visibles sin fotografías incorporadas. Provisional.')
    M=Model('Encuentro_Trigo7',(41,-33,80),autor)
    trigo7(M);trigo8(M)
    M.finish(c)
    Q=Model('Portal_Trigo7',(41,-33,80),autor)
    portal(Q);aux=bpy.data.collections.new('03 · Lectura parcial del portal y barandilla')
    s.collection.children.link(aux)
    Q.finish(aux)
    uso=os.getenv('PORTAL','0')=='1'
    for o in Q.objs:o.hide_render=not uso
    if uso:M.objs.extend(Q.objs)
    meta=dict(sustituye_visual=[],sobre_parte=[542,747,748],frentes=['F0542-00-030','F0747-00-000','F0748-00-008'],
              origen='EPSG:25830 trasladado. Metros Blender, glTF (x,z,−y).',referencia=autor,
              requiere='Esquina25_ensayo y las masas base. Contacto con Castillo y Carcel. Sin colisiones nuevas.',
              limites='Consulta de estudio, no integrar automáticamente. Sin base para reconstruir todo el testero, detalles de apertura o el pretil entre 8 y 9. Ver LEEME.md.',
              portal_parcial_en_glb=uso,malla=M.export())
    aux.hide_viewport=not uso
    (carpeta/(M.name+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(carpeta/(M.name+'.blend')),compress=True)
