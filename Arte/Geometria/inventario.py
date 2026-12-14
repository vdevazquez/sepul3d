"""Registro completo en planta y contraste entre capas. CPython 3.12 y Shapely 2.2."""
from pathlib import Path
import math,csv,json,sys,collections
from shapely import Polygon,Point,LineString,STRtree,box
from shapely.ops import nearest_points
root=Path(__file__).resolve().parent
src=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root.parents[1]/'BaseOriginal'
def read(key):return json.loads((src/'Base_Sepulveda'/(key+'.json')).read_text(encoding="utf-8"))
def save(name,v):(root/(name+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def table(name,cols,rows):
    with (root/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';');w.writerow(cols.split('|'))
        for row in rows:
            assert len(cols.split('|'))==len(row),(name,cols,row)
            w.writerow(row)
def round2(v):return round(v,2)
def part(i):return f'Parte_{i:04d}'
v=read('Volumenes_Catastro')
p=[Polygon(t[0],t[1:]) for f,t in v]
assert all(a.is_valid for a in p)
index=STRtree(p)
r=read('Calles_OSM')
ri=[a for a in r if not a[3] and not a[4]]
rd=[LineString(a[2]) for a in ri]
rid={row[-1]:row[2] for row in r}
roads=STRtree(rd)
m=read('MDT05')
def ht(x,y):
    i,j=[min(298.9999,max(0,t)) for t in ((747.5-y)/5,(747.5+x)/5)]
    a,b=int(i),int(j)
    u,v=i-a,j-b
    return (1-u)*((1-v)*m[a][b]+v*m[a][b+1])+u*((1-v)*m[a+1][b]+v*m[a+1][b+1])
suelo=json.loads((root.parent/'Nube'/'suelo2025.json').read_text(encoding="utf-8"))
from recortes import Retales
retales=Retales()
def ht25(x,y):
    # La misma diagonal SO–NE de los triángulos del ensayo en los tres motores.
    i,j=(152.5-y)*2,(152.5+x)*2
    if not (0<=i<610 and 0<=j<610):return None
    a,b=int(i),int(j)
    real=retales.elevation(x,y,a,b)
    if real is not None:return 900+real
    u,v=i-a,j-b
    g=suelo
    return 900+((1-u-v)*g[a][b]+u*g[a+1][b]+v*g[a][b+1] if u+v<=1 else (u+v-1)*g[a+1][b+1]+(1-u)*g[a][b+1]+(1-v)*g[a+1][b])
def nearht(x,y):return m[round((747.5-y)/5)][round((747.5+x)/5)]
pilot=['292739224','32451203','32451172','31729919']
pts=[rid[pilot[0]],rid[pilot[1]],rid[pilot[2]],rid[pilot[3]][:6]]
for A,B in zip(pts,pts[1:]):assert A[-1]==B[0]
line=LineString(pts[0]+sum([t[1:] for t in pts[1:]],[]))
up=LineString(rid['292662915'][::-1])
access=LineString(rid['35913295'][-6:][::-1]+rid['1080409813'][:1]+rid['292662908'][6::-1])
assert rid['292662910']==[[-4.56,-25.63],[-5.27,-32.15]]
sections={'Inicio':line,'Subida':up,'Enlace':access,'Barbacana':LineString(rid['32451172']),'Museo':LineString(rid['31729919'][5:9]),'Plaza':LineString(rid['32451122'])}
profile=[];sections_out={};cross=[]
def segment_info(name,g):
    ia=int(index.nearest(g));u,w=nearest_points(g,p[ia])
    z0=ht(*g.coords[0]);z1=ht(*g.coords[-1])
    proj=[g.project(Point(pt)) for pt in g.coords]
    distances=sorted(set([0.,g.length]+[i*.25 for i in range(1,math.ceil(g.length*4))]+proj))
    samples=[]
    for d in distances:
        a=g.interpolate(d);b=ht(a.x,a.y)
        j=Point(a.x,a.y);h=int(index.nearest(j))
        samples.append([d,a.x,a.y,b,nearht(a.x,a.y),h,j.distance(p[h])])
    nube=[]
    for d,x,y,b,b2,h,dist in samples:
        l=ht25(x,y);assert l is not None;nube.append(l)
        profile.append([name,round(d,4),round(437250+x,4),round(4572050+y,4),round(b,4),b2,round(b-b2,4),part(h),round(dist,4),round(100*y,3),round(100*x,3),round((b-900)*100,3),round(l,4),round(l-b,4),round((l-900)*100,3)])
    z=[a[3] for a in samples]
    comp={'cota_inicial_m':round(nube[0],4),'cota_final_m':round(nube[-1],4),'cota_min_m':round(min(nube),4),'cota_max_m':round(max(nube),4),
        'desnivel_m':round(nube[-1]-nube[0],4),'pendiente_media_neta_pct':round(100*(nube[-1]-nube[0])/g.length,3),
        'longitud_muestreada_xyz_m':round(sum(math.hypot(u[0]-w[0],a-b) for u,w,a,b in zip(samples,samples[1:],nube,nube[1:])),4),
        'delta_max_mdt_bilineal_m':round(max(abs(a-b) for a,b in zip(nube,z)),4)}
    return {'ensayo_2025':comp,'longitud_planta_m':round(g.length,5),'longitud_muestreada_xyz_m':round(sum(math.hypot(u[0]-w[0],u[3]-w[3]) for u,w in zip(samples,samples[1:])),4),
    'cota_inicial_m':round(z0,4),'cota_final_m':round(z1,4),'cota_min_m':round(min(z),4),'cota_max_m':round(max(z),4),
    'desnivel_m':round(z1-z0,4),'pendiente_media_neta_pct':round(100*(z1-z0)/g.length,3),
    'parte_mas_cercana':part(ia),'separacion_m':round(g.distance(p[ia]),5),'punto_del_eje':list(u.coords[0]),'punto_de_huella':list(w.coords[0]),
    'delta_max_muestreo_m':round(max(abs(a[3]-a[4]) for a in samples),4)}
for name,g in sections.items():sections_out[name]=segment_info(name,g)
for n,t,pts,b,u,oid in r:
    g=LineString(pts)
    for i in index.query(g,predicate='intersects'):
        h=p[i].intersection(g)
        if h.length<.0005:continue
        cross.append([oid,n,t,b,u,part(i),round(h.length,4),h.wkt,'comprobar nivel, umbral y paso'])
table('Perfiles','trayecto|s_m|ETRS_E_m|ETRS_N_m|MDT_bilineal_m|MDT_vecino_m|delta_m|parte_mas_cercana|distancia_xy_m|UE_X_cm|UE_Y_cm|UE_Z_cm|LiDAR_2025_m|dif_2025_MDT_m|UE_Z_2025_cm',profile)
table('Intersecciones','OSM|nombre|tipo|puente|tunel|parte|longitud_m|WKT_local_m|accion',cross)
save('secciones',sections_out)
# Registro de frentes. Las aristas del contorno se inspeccionan en su orden original.
castle='castillo.jpg · regidor.jpg'
credit='DGC 40227, 21/08/2026 · IGN MDT05, recuperado 13/12/2026'
lic='DGC derivado sin carácter oficial · IGN CC BY 4.0'
fields=['Aberturas','Alero','Material','Color','Singulares','Foto','Fecha','Licencia foto','Discrepancias']
salv='Contrastar acceso, peldaños y encuentro de muros. Pórtico y torre con cotas parciales en LiDAR.csv.'
special={
(395,3):['dos niveles de vanos pareados, parteluz superior','cubierta a cuatro aguas','sillería y metal','caliza ocre y sombra','campanas y cable','santorre.jpg · vista2017.jpg','2008 y 2017','ver Referencias/LEEME.md',salv],
(396,4):['vano de medio punto','faldón','piedra y hierro','caliza ocre','reja, seis tabicas de ensayo y llegada','salv2011.jpg · vista2017.jpg · control Levante','2010, 2011, 2012 y 2017','ver Referencias/LEEME.md y Subida/Levante_ensayo.json',salv+' Profundidades y separación hasta la reja sin medir en campo.'],
(396,5):['cuatro pares de arcos','faldón a sur','piedra','caliza ocre','columnas, murete y cornisas','salv2011.jpg · sanexterior.jpg','2008 y 2011','ver Referencias/LEEME.md',salv],
(540,10):['PB dos contraventanas y portal central. P1 tres balconeras. P2 dos rejas','cornisa y bordillo de teja','sillería, madera, forja','caliza cálida, madera oscura','reloj, escudo, balcón, cable, bajante y placas',castle,'02/2025','CC BY-SA 4.0','Detalle en Castillo.csv. Sin escala vertical medida.'],
(542,29):['PB dos escaparates y acceso. P1 y P2 tres huecos cada una','canalón y teja','mampostería, vidrio y hierro','ocre y teja apagada','toldos y cableado',castle,'02/2025','CC BY-SA 4.0','Límite lateral y rasante por comprobar.'],
(591,1):['paso abovedado y una ventana alta','borde de teja','mampostería, dovelas y metal','piedra oscurecida y teja','imposta, placa y cableado','ecce.jpg','2017','ver Referencias/LEEME.md','El volumen de origen obtura el paso. Gálibo por medir.'],
(591,4):['paso retranqueado, vano alto pequeño y balconera','viga y borde de cubierta','mampostería, revoco y metal','caliza, ocre y gris','farol, placa y cableado','galería municipal 08, solo consulta','sin datar','derechos reservados','Linde con 0590 y proyección del paño alto pendientes.'],
(586,0):['portal y tres ventanas de medio punto','teja','revoco, piedra y madera','revoco claro, ocre y teja','luminaria, cruz, jambas','principal.jpg · lateral.jpg','09/2024','ver Referencias/LEEME.md','El hito OSM cae en otra parte. Faltan cotas de umbral.']}
for edge,features in [((817,0),'PB escaparate y acceso. P1 a P3 dos balconeras por planta en este tramo.'),((819,3),'PB escaparate con toldo. P1 a P3 una balconera por planta en este tramo.'),((819,2),'Extremo de la fachada clara, sin hueco distinguible en este tramo.')]:
    special[edge]=[features,'teja y canalón','revoco, piedra, madera, vidrio y hierro','blanco cálido y piedra','balcón corrido, farol, bajante y cableado en conjunto','norte.jpg · oblicua 2016','2012 y 2016','CC BY-SA 3.0 y 4.0','Interpretación conjunta de tres tramos 0817 y 0819 en Norte.csv. Pie oculto y comercios por verificar.']
# La toma oblicua documenta también la parte alta de dos lados de 0539.
# Su extremo inferior comparte medianera con 0542 en el plano catastral.
for edge,features in [
    ((539,56),'Paño alto sobre 0542. Tres huecos parcialmente ocultos, dos balconeras y un vano lateral.'),
    ((539,57),'Paño alto sobre 0542. Un hueco parcialmente visible junto a la prolongación del alero.'),
    ((541,5),'PB acceso lateral y escaparate bajo arco con columna. En el conjunto de 0541 y 0542, cuatro balconeras y tres huecos altos.'),
    ((542,33),'PB ventana con reja y portal. Continúan las balconeras y los huecos altos de 0541.'),
    ((542,32),'Encuentro en chaflán y arco ciego. Sin paso documentado.'),
    ((542,31),'PB portal de la antigua cárcel. P1 balconera y dos vanos laterales. P2 dos huecos.')]:
    special[edge]=[features,'cornisa y canalón','mampostería, vidrio, madera y hierro','piedra clara y madera oscura',
       'bajante, placa, enrejado, leyenda institucional y farol en el conjunto','carcel.jpg','02/07/2016','CC BY-SA 4.0','Carcel.csv. La sombra de la cubierta impide medir el suelo. Comprobar cotas y visión de las piezas altas.']
special[551,1]=['PB cuatro vanos enrejados y portal. P1 dos pares laterales y balconera central.','canalón y teja','revoco, madera, piedra y hierro','caliza y ocres','bajantes, faroles, balcón, banderas, escudos, bancos y maceteros','casa.jpg','11/10/2025','CC BY-SA 4.0','Zócalo escalonado y rasante junto al umbral por medir.']
special[821,7]=['PB tres huecos aparentes. Tres filas de tres balconeras.','cornisa y teja','revoco, piedra y forja','ocre claro','barandillas, farol y toldo','norte.jpg','18/08/2012','CC BY-SA 3.0','Extremo junto a 0834, pie de fachada y vigencia de toldos por comprobar.']
special[834,4]=['PB dos huecos aparentes. Tres filas de dos balconeras.','cornisa y teja','revoco, piedra y forja','arena y piedra','barandillas y balcones','norte.jpg y vistas de Luis Rogelio HM','18/08/2012 con contraste de 2009 y 2015','CC BY-SA 3.0 y CC BY-SA 4.0','Planta baja y color actual por comprobar. Se conserva la cubierta LiDAR.']
from Barbacana.lectura import data as leer_barbacana
special.update(dict(leer_barbacana()))
special[538,0][4]='alféizar, carpintería y paños claros tras reja, registros de servicio, bajante y cable'
special[538,0][-1]='Ajuste de Barbacana 1 a partir de la vista de 2015. Solo se interpreta una banda de 2,27 m en el retorno. Sin verificación del resto, las medidas ni la vigencia actual.'
for i in [758,759]:
    special[i,1]=['En ambos tramos, cuatro vanos en planta baja y dos plantas altas de entramado con dos huecos por nivel.','teja','revoco, madera y piedra','blanco y nogal','soportal, columnas y balcón','sur19.jpg · Luis Rogelio HM','30/08/2009','CC BY-SA 4.0','Vigencia, vuelo, pilares y fondo sin comprobación terrestre.']
for f in [(750,2),(750,1),(748,3),(748,2),(747,1)]:
    desc='PB dos huecos y una balconera alta.' if f==(750,2) else 'En el lateral completo, cuatro vanos y una ventilación en PB y cuatro huecos arriba.'
    special[f]=[desc,'cubierta según LiDAR de 2025','revoco y piedra','arena','banco, maceteros y escalones','DGC · contraste exterior de España 25 y Trigo 8','13/04/2015','consulta de contraste, original sin redistribuir','Encuentro de esquina, peldaños y extensión del balcón por verificar.']
if (root.parent/'Referencias/Sur24_ensayo.glb').exists():
    for i,js,num,desc,detail in [
        (751,[2,3],24,'En las dos aristas, un vano por nivel en PB y dos pisos altos.','balcón de esquina y farol'),
        (751,[4,5],24,'Paño de retorno ciego en la zona visible.','continuidad del balcón'),
        (751,[6],24,'Un vano en cada una de tres plantas y un respiradero arriba.','balcones y bajante'),
        (752,[1],23,'Un vano por planta en cuatro niveles.','balcones, reja y bajante'),
        (753,[3],22,'Dos huecos en PB y un hueco en cada una de tres plantas altas.','balcones y ménsulas'),
        (756,[4],21,'Un hueco en cada una de tres plantas.','balcón, farol y bajante'),
        (757,[1],20,'Dos huecos en PB y uno por planta en tres niveles altos.','viga sobre pilares y balcón')]:
        for j in js:
            special[i,j]=[desc,'cubierta según LiDAR de 2025','revoco, piedra, madera y metal','arena y piedra',detail,'DGC · contraste exterior de España '+str(num),('13' if num>=21 else '14')+'/04/2015','consulta de contraste, original sin redistribuir','Revisar el retranqueo y las cotas independientes de cada nivel.']
if (root.parent/'Subida/Codo_ensayo.glb').exists():
    for f in [(530,5),(530,6)]:
        special[f]=['En el conjunto, PB puerta y ventana con reja y dos balcones arriba.','cubierta observada en 2025','revoco y piedra','pendiente','farol, placa, cable y bajante','DGC · exterior de Subida El Salvador 4 y 6','13/04/2015','consulta de contraste, original sin redistribuir','Muro y contacto con el peldañeado sin medir.']
    special[531,3]=['Paño sin vanos observables desde SE.','cubierta a cuatro aguas','piedra','pendiente','torre','DGC · exterior de Subida El Salvador 8','13/04/2015','consulta de contraste, original sin redistribuir','No se conoce el resto de paños.']
if (root.parent/'Subida/Teatro_ensayo.glb').exists():
    special[535,2]=['Puerta opaca de dos hojas en PB y ventana superior.','cubierta observada en 2025','mortero y madera','mortero claro','escudo, placa del Teatro Bretón, farol y bajante','Ayuntamiento y comprobación exterior DGC','por confirmar','solo consulta','Umbral y transición de la escalera por medir.']
    special[534,0]=['Paso bajo vuelo. Ningún acceso garantizado.','cubierta observada en 2025','madera y muro','pendiente','vigas','Ayuntamiento y comprobación exterior DGC','por confirmar','solo consulta','Gálibo, apoyos y conexión sin comprobar.']
from lecturas import agregar
nuevos_plaza=agregar(special)
edges=[];front=[];links=[];shots=[];acount=0
for i,(floors,rings) in enumerate(v):
    for k,ring in enumerate(rings):
        pairs=list(zip(ring,ring[1:]+ring[:1]))
        direction=1 if sum(x*b-y*a for (x,y),(a,b) in pairs)>0 else -1
        if k>0:direction=-direction
        for j,(A,B) in enumerate(pairs):
            L=math.dist(A,B)
            if L<.0001:continue
            key=f'F{i:04d}-{k:02d}-{j:03d}'
            nx=(B[1]-A[1])*direction/L;ny=(A[0]-B[0])*direction/L
            bearing=(math.degrees(math.atan2(nx,ny))+360)%360
            x,y=[(a+b)/2 for a,b in zip(A,B)]
            a=Point(x,y)
            test=Point(x+nx*.03,y+ny*.03)
            overlaps=[int(h) for h in index.query(test,predicate='within') if h!=i]
            manual=special.get((i,j)) if k==0 else None
            reason='patio' if k else 'posible medianera' if overlaps else 'sin eje visible en planta'
            match=None
            if (not overlaps and not k) or manual:
                cand=sorted(roads.query(box(x-40,y-40,x+40,y+40)),key=lambda h:rd[h].distance(a))
                for h in cand:
                    u=rd[h].interpolate(rd[h].project(a))
                    d=a.distance(u)
                    if d>40:break
                    if d<=.031:continue
                    if ((u.x-x)*nx+(u.y-y)*ny)/d<.22:continue
                    sight=LineString([test,u])
                    if len(index.query(sight,predicate='intersects'))>0:continue
                    match=(h,u);break
            # La dirección del inmueble y la vista de control aclaran la calle en los
            # frentes de plaza que quedaban más próximos a la prolongación de otro eje.
            plaza=(i,j) in [(817,0),(819,2),(819,3),(757,1),(758,1),(759,1)]
            if manual and ((i==539 and j in [56,57]) or i==591 or (i,j)==(590,4) or plaza):
                street='32451122' if plaza else '292739224' if i==539 else '31729919'
                h=next(h for h,row in enumerate(ri) if row[-1]==street)
                u=Point((5.81,73.61) if j==4 else (-7.24,80.30)) if i==591 else rd[h].interpolate(rd[h].project(a))
                match=(h,u)
            if manual and (i,j)==(556,4):
                # Banda alta del hastial exterior sobre la cubierta 0554. El pie
                # queda oculto por el edificio contiguo. C99 en el eje de Alfonso VI.
                h=next(h for h,row in enumerate(ri) if row[-1]=='32451179')
                match=(h,Point(26.53,71.29))
            if manual and (i,j)==(537,2):
                # Banda alta del Teatro. La visibilidad es vertical sobre el 0533.
                # La posible medianera inferior se conserva en colindantes_aparentes.
                h=next(h for h,row in enumerate(ri) if row[-1]=='32451172')
                match=(h,rd[h].interpolate(rd[h].project(a)))
            if manual and (i,j)==(830,0):
                # Fondo cubierto. Su cara da a la misma calle innominada que
                # el arco de 0829. No se fuerza el eje de plaza a 60 m de la esquina.
                h=next(h for h,row in enumerate(ri) if row[-1]=='958658330')
                match=(h,rd[h].interpolate(rd[h].project(a)))
            if manual:assert match is not None,key
            if match:
                h,u=match
                n,t,_,_,_,oid=ri[h]
                reason='candidato'
                links.append([key,n or 'vía sin nombre',oid,t,round2(a.distance(u)),round2(u.x+437250),round2(u.y+4572050),'correspondencia por verificar'])
            edges.append([key,part(i),k,j,*A,*B,round(L,3),round(bearing,2),round(ht(x,y),3),reason,','.join(part(h) for h in overlaps)])
            if not match:continue
            prio=next((key for key,dist in [('Inicio',15),('Subida',12),('Enlace',10),('Museo',16),('Plaza',23)] if sections[key].distance(a)<dist),'resto')
            if manual and i in [395,396,506,507,527]:prio='Subida'
            if manual and i in (539,556):prio='Inicio'
            if manual and i==571:prio='Museo'
            if manual and i in [488,489,490,491,492,493]:prio='Enlace'
            if manual and (plaza or (i,j) in nuevos_plaza) and prio=='resto':prio='Plaza'
            details=manual or ['pendiente']*5+['','','','faltan levantamiento y contraste lateral']
            state='aproximado' if manual else 'pendiente'
            if i==543 and j in [4,5,6] and not k:
                # Existe un contraste entre vuelos, pero se desconoce el alzado actual.
                details=['sin atribuir','sin cubierta continua en 2025','pendiente','pendiente','solo medianeras y superficie irregular del ensayo de altura','DGC, PNOA MA julio 2023, expedita y LiDAR 2025','13/04/2015, julio 2023 y 13/09/2025','DGC solo consulta, PNOA CC BY 4.0','La cubierta de 2023 difiere del vuelo de 2025. Cierre y estado actual pendientes de inspección.']
                state='pendiente'
            front.append([key,part(i),prio,n or 'vía sin nombre',oid,credit,lic,round(bearing,2),round(L,3),round(ht(*A),3),round(ht(*B),3),floors,*details,state,*[round(ht25(*point),3) if ht25(*point) is not None else '' for point in (A,B)]])
            if prio!='resto':
                shots.append([key,part(i),prio,n,round2(437250+A[0]),round2(4572050+A[1]),round2(437250+B[0]),round2(4572050+B[1]),round2(437250+u.x),round2(4572050+u.y),round2((ht25(u.x,u.y) or ht(u.x,u.y))+1.65),round((math.degrees(math.atan2(x-u.x,y-u.y))+360)%360,2),
                    'frontal, dos oblicuas, cota de calle baja frente al farol, altura del brazo y sección del acceso al paso inferior' if key=='F0491-00-002' else 'escarpe de la cubierta vecina, perfil alto del hastial, apoyo de balcones y lectura lateral desde Alfonso VI' if key in ['F0556-00-004','F0556-00-005'] else 'frontal y dos oblicuas desde vía pública, una ida y una vuelta, rasante, huecos, alero y redes','comprobar itinerario y seguridad in situ','pendiente'])
            if manual:acount+=1
assert acount==len(special)
table('Tramos_DGC','id|parte|anillo|indice_arista|local_X0|local_Y0|local_X1|local_Y1|ancho_m|azimut_exterior_grados|cota_MDT_m|clasificacion|colindantes_aparentes',edges)
table('Vias_candidatas_OSM','id|nombre_candidato|OSM|tipo|distancia_m|E_control|N_control|aviso',links)
table('Frentes','id|parte|sector|via_candidata|OSM|fuente_y_fecha|licencia|azimut_exterior_deg|ancho_m|cota_inicial_MDT_m|cota_final_MDT_m|plantas_DGC|huecos_por_planta|alero|material|color|singulares|foto_de_control|fecha_foto|licencia_foto|discrepancias|estado|cota_ensayo2025_A_m|cota_ensayo2025_B_m',front)
table('Tomas','id|parte|sector|via_candidata|esquina_E0|esquina_N0|esquina_E1|esquina_N1|E_control_sugerido|N_control_sugerido|Z_lente_sugerida_2025_m|azimut_cam_grados|guion|precaucion|estado',shots)
summary={'aristas':len(edges),'clasificacion':collections.Counter(row[-2] for row in edges),'frentes_candidatos':len(front),'estados':{'verificado':0,**collections.Counter(row[-3] for row in front)},'partes_con_candidato':len(set(row[1] for row in front)),
         'por_sector':collections.Counter(row[2] for row in front),'tomas_prioritarias':len(shots),'candidatos_aproximados':[row[0] for row in front if row[-3]=='aproximado'],'intersecciones_eje_volumen':len(cross),
         'definicion':'Tramos de huella, no edificios. Inferencia de visibilidad XY o control fotográfico. Calle candidata por comprobar.'}
save('registro',summary)
print(json.dumps(summary,ensure_ascii=False,indent=2))
