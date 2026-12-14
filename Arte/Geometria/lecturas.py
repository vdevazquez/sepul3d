"""Observaciones fotográficas para el registro de frentes. Revisión por paños y fecha de cada fuente."""
from pathlib import Path
import json
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
ref=root.parent/'Referencias'
def agregar(special):
    special[586,41]=['Par de vanos de campanario. Una campana en el derecho.','teja sobre cornisa','piedra, revoco, madera y metal','revoco arena y sombra','campana, contrafuerte y reloj de sol','Arinaga · campanario.jpg y principal.jpg · Commons','25/09/2024','CC0 1.0','La torre ya estaba modelada en H05. Lectura corregida del inventario. Pendientes profundidad, grueso del muro y medida del reloj.']
    if (root.parent/'Subida/Poniente/Salvador_H06.glb').is_file():
        special[396,0]=['Un vano de medio punto con reja y remate horizontal.','faldón','piedra y hierro','caliza y hierro en sombra','paso nominal de 1,765 m entre jambas, cerrado','Rowanwindwhistler · vistas 17 y 19 de poniente · Commons y LiDAR 2025','2012 y 13/09/2025','CC BY-SA 3.0, adaptación CC BY-SA 4.0 · PNOA CC BY 4.0','Reja propuesta a 0,233 m de la jamba. Anclajes y herrajes inferiores pendientes. Galería sin acceso.']
    if (ref/'Fernan12_ensayo.glb').is_file():
        for r in read(ref/'Fernan12_ensayo.json')['tramos']:
            j=int(r['tramo'][-3:])
            special[571,j]=[r['alcance'],'alero sobre canecillos y teja curva','mampostería revocada, piedra, madera y hierro','arena y contraventana verdosa','un solo testero compartido por los tramos 005 y 006. Seis huecos en total.','Fernán González 12 · DGC exterior y PECH, ficha 390, pp. 257–258. LiDAR 2018 y 2025','13/04/2015, PECH de 2016 y vuelos de 2018 y 2025','DGC y PECH solo contraste. PNOA CC BY 4.0','Fondo y altura de la puerta, vuelo exacto y herrajes por medir. La cubierta y el pretil son provisionales.']
    if (root/'Castillo_ensayo.glb').exists() and read(root/'Castillo_ensayo.json').get('tambor_norte'):
        if read(root/'Castillo_ensayo.json').get('variante')=='Reloj_E':
            special[540,10][4]='reloj, escudo, balcón, cable, bajante y placas. En segundo plano espadaña con dos campanas y cruz'
            special[540,10][5]='castillo.jpg, Castillo de Fernán González 2016, Plaza de España 2018. Ver Castillo/Mirada/LEEME.md'
            special[540,10][6]='2016, 2018, 2025'
            special[540,10][7]='Ver Castillo/Mirada/LEEME.md. PNOA CC BY 4.0'
            special[540,10][8]='Espadaña sobre el cuerpo interior. Herrajes, nido variable y alturas sin medida de campo. Lectura condicionada por el recorte de las fotos.'
        special[539,9]=['Paramento continuo en la vista de control','torreón · cota según LiDAR de 2025','mampostería','caliza y ocres','placa, indicación y paso de cables','castillo.jpg y regidor.jpg','18/02/2025','CC BY-SA 4.0','Se conserva la arista DGC. La curvatura del remate, los salientes y las juntas requieren medición.']
    if (ref/'Ladera_ensayo.glb').exists():
        for r in read(ref/'Ladera_ensayo.json')['tramos']:
            i,j=int(r['tramo'][1:5]),int(r['tramo'][-3:])
            special[i,j]=[r['alcance'],'alero estimado del vuelo 2025','mampostería y revoco con marcos de piedra','caliza con ocre','huecos y salientes sin nombres ni publicidad','Michael Jean · Sepúlveda, Segovia.jpg · Commons y contraste PECH 335','publicación 06/09/2013, toma sin fechar','CC BY-SA 3.0 · PECH solo observación','Alturas relativas y detalles de los marcos estimados. Falta el arranque en los portones y la situación tras la fecha de la fotografía.']
    if (root/'Alfonso_ensayo.glb').exists():
        for r in read(root/'Alfonso_ensayo.json')['tramos']:
            j=int(r['tramo'][-3:])
            if j in (4,5):
                special[556,j]=[r['alcance'],'doble vertiente y hastial según LiDAR de 2025','mampostería, marcos de piedra, metal y madera','revoco claro y marcos ocres','tres plataformas, reja en arco y orificio de ventilación' if j==5 else 'esquina sobre la cubierta de 0554, sin portal','PECH, ficha 572. DGC 40227 BU y AD. Control de cubierta en vuelos de 2018 y 2025','ficha sin fecha de captura confirmada, vuelos de 2018 y 2025','DGC y PECH solo contraste. PNOA CC BY 4.0','Permanencia de balcones, luces y persianas, vuelo real de losa y profundidad de cierre por confirmar. El ángulo junto a 0554 tiene el pie oculto.']
                continue
            special[556,j]=[r['alcance'],'doble vertiente de 2025','mampostería y recercados de piedra','ocres','farol, balcón corrido, dos balcones cortos y bajantes','DGC · Alfonso VI 1 y Barbacana 12. Placa del número 1 en la noticia 9486 de El Pregonero','14/04/2015 y 2024','Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda. Solo consulta, sin reproducción gráfica.','Pie del portal izquierdo oculto. Desnivel interpolado al oeste, 57,71 grados en el terreno exterior. Franja de apoyo de la reja derecha y placa sin medir. Uso del hueco derecho pendiente.']
    if (root/'Bajada_ensayo.glb').exists():
        for r in read(root/'Bajada_ensayo.json')['tramos']:
            i,j=int(r['tramo'][1:5]),int(r['tramo'][-3:])
            n=4 if i==491 else 2
            special[i,j]=[r['alcance'],'alero estimado de 2025','revoco, madera y metal','marfil' if n==4 else 'arena y turquesa','canes, rejas y farol' if n==4 else 'acceso alto y redes de servicio','DGC · Bajada de San Esteban '+str(n),'13/04/2015','consulta de contraste, original sin redistribuir','Reparto entre los quiebros sin comprobar. Rasante oculta bajo el pretil y llegada al túnel sin medición.']
    if (root/'Remate_ensayo.glb').exists():
        special[585,5]=[read(root/'Remate_ensayo.json')['tramos'][0]['alcance'],'remate y dos niveles de 2025','piedra, revoco y teja','provisional','cambio de altura sobre la misma huella','DGC · Barbacana 9','14/04/2015','consulta de contraste, original sin redistribuir','Encuentro de cubiertas sin resolver entre 2,97 y 4,18 m. El extremo sur requiere inspección de campo.']
        if read(root/'Remate_ensayo.json').get('version')=='B9':
            special[585,5][4:]=['canalón, bajante, cableado, conducto, ventana enrejada y hueco alto','DGC · Barbacana 9 y A. Blanco · El Pregonero · B9','14/04/2015 y 26/09/2026','contraste exterior, sin reproducción. Ver Barbacana/Nueve','Acceso probable de la franja de cubierta baja. La posición del quiebro depende de la cota LiDAR. Extensión de la roca, alturas y jambas sin medir.']
    if (root.parent/'Subida/Eulogio_ensayo.glb').exists():
        for i,j,desc,detail,date,page in [
            (506,5,'PB puerta y ventana enrejada. Dos balcones individuales y una galería con dos huecos.','galería, barandilla, luz, placa y cableado','18:34:06',192),
            (507,4,'En la parte saliente se aprecia una ventana baja con reja y una contraventana.','reja y contraventana','18:33:52',194),
            (507,5,'Quiebro de la entrada. Cajas de servicio. Sin huecos asignados.','cajas y cableado','18:33:52',194),
            (507,6,'Acceso al fondo del quiebro y contraventana superior.','zócalo de fábrica','18:33:52',194)]:
            special[i,j]=[desc,'cubierta según LiDAR de 2025','revoco, madera, piedra y hierro','arena y piedra',detail,'DGC · exterior de plaza de Eulogio Horcajo y PECH, catálogo p. '+str(page),'13/04/2015 '+date+' y PECH de 2016','consulta de contraste, originales sin redistribuir','Posición de huecos y contacto de fachada con el suelo por comprobar. El paño norte de la Subida queda pendiente.']
    if (root.parent/'Subida/Fernan5_ensayo.glb').exists():
        for j,desc in [
            (2,'Parte este. Ventana baja con reja, balcón individual y respiradero alto parcialmente visible. Puerta compartida con la arista 003.'),
            (3,'Parte oeste. Hueco bajo enrejado y balcón individual. Puerta compartida con la arista 002.')]:
            special[527,j]=[desc,'cubierta según LiDAR de 2025','piedra, madera, revoco y metal','arena','dos balcones, antena, persianas y macetas en el conjunto','DGC · exterior de Fernán González 5 y Subida 4, PECH pp. 217 y 218 para la dirección','13/04/2015 y catálogo de 2016','consulta de contraste, originales sin redistribuir','Hastial único de seis huecos sobre dos aristas. La otra fachada y los restantes lados siguen pendientes.']
    if (root/'Ala537_ensayo.glb').exists():
        special[537,2]=[read(root/'Ala537_ensayo.json')['tramos'][0]['alcance'],'doble vertiente según LiDAR de 2025','mampostería y remate oscuro','piedra clara','esquina de fábrica','DGC · comprobación exterior desde Barbacana 3','13/04/2015','consulta de contraste, original sin redistribuir','Solo la parte alta sobre el alero de 0533. El diseño de esquina y la cota del encuentro requieren medición de campo.']
    if (ref/'Encuentro_ensayo.glb').exists():
        for r in read(ref/'Encuentro_ensayo.json')['tramos']:
            i,j=int(r['tramo'][1:5]),int(r['tramo'][-3:])
            if i==542:
                obs='piedra y metal'
                detalle='farol y bajante'
                foto='carcel.jpg · Benjamín Núñez González, DGC Trigo 6 y 8, PECH anexo 4'
                fecha='02/07/2016, DGC 13/04/2015 y catálogo de 2016'
                lic='CC BY-SA 4.0 en carcel.jpg. DGC y PECH solo consulta'
                limite='El posible portal se mantiene en un estudio separado. La fábrica continua no prueba la ausencia de huecos.'
            else:
                obs='revoco, piedra y hierro'
                detalle='ménsulas, vuelo y bajante'
                foto='DGC Trigo 8 y 9. PECH anexo 4, p. 315'
                fecha='DGC 13/04/2015 y catálogo de 2016'
                lic='consulta de contraste, originales sin redistribuir'
                limite='Falta levantar la parte oculta, vuelo, rasante, semisótano y posición exacta del pretil.'
            special[i,j]=[r['alcance'],'estimación sobre 2025',obs,'provisional',detalle,foto,fecha,lic,limite]
    if (root/'Castillo_ensayo.json').exists() and read(root/'Castillo_ensayo.json').get('frente_29'):
        special[542,29][4:]=['dos toldos plegados, rejas, cableado, placa y dos cajas',
                'castillo.jpg, regidor.jpg y ángulos de 2016 y 2018. Ver Planeamiento/Fuentes.csv',
                '02/07/2016, 01/04/2018 y 18/02/2025','CC BY-SA 4.0 y CC BY 2.0',
                'Ver Frente29.json. Comprobar el primer eje, las carpinterías, el despiece y las terminaciones. Varían los toldos y la iluminación.']
        special[542,31][-1]='El resalte de la fábrica se ajusta para dejar visible la bajante en el giro. Ver Alero31.json. Pendientes las medidas del reloj de sol de la esquina de 0542/30.'
        special[542,32][-1]='Moldura y juntas del chaflán a verificar. La continuidad del tubo se comprueba en Alero31.json.'
        special[542,33][-1]='La lectura de la cornisa continúa hasta 0541. Revisar la coincidencia entre faldones del vuelo y el quiebro del plano de fachada.'
        # El nuevo ajuste del reloj requiere el encuentro y su malla de cubierta.
        if (ref/'Encuentro_ensayo.glb').exists() and read(ref/'Encuentro_ensayo.json')['malla']['triangulos']>=21866:
            special[542,30][4:]=['farol, bajante y reloj solar en esquina con gnomon',
                'carcel.jpg, PECH, DGC Trigo 6–8, El Pregonero y AARS. Ver Planeamiento/Fuentes.csv',
                '2015, 2016, 2018 y febrero de 2026. La toma elevada no está fechada.',
                'CC BY-SA 4.0 en carcel.jpg. Resto solo consulta.',
                'El posible portal se mantiene en un estudio separado. La restauración del gnomon está documentada en 2026. Medir su orientación y el estado del suelo.']
    if (ref/'Cruce_ensayo.glb').exists():
        for r in read(ref/'Cruce_ensayo.json')['tramos']:
            i,j=int(r['tramo'][1:5]),int(r['tramo'][-3:])
            site='Santos Justo y Pastor 1' if i==566 else 'Travesía Caballeros Pardos 2'
            detail={2:'portada y balcones',3:'mampostería y quiebro',4:'retorno de sillería'}.get(j) if i==566 else 'vuelo y rejas'
            note='Extensión del retorno, composición de piso y altura por confirmar.'
            if i==566:note='Cubierta con ecos clasificados como suelo en 2025. Comprobar perfil del frontón, vuelos y distribución de cada planta.'
            special[i,j]=[r['alcance'],'estimación sobre 2025','piedra, madera y metal','acabados provisionales',detail,'DGC · '+site,'13/04/2015','consulta de contraste, original sin redistribuir',note]
    if (root.parent/'Trigo/Sur_ensayo.glb').exists():
        for i,j,info,detalle in [
                (549,2,'En 0549–0550, dos puertas y dos balcones a distinta altura y otros huecos menores.','cableado y soporte'),
                (550,0,'Retorno del frente del 2. Se interpreta en conjunto con 0549.','cableado y soporte'),
                (552,0,'Portón y vanos con persiana en el alzado.','franjas, barandilla, mástil y papelera estimada')]:
            special[i,j]=[info,'cubierta según control LiDAR de 2025','revoco, madera y metal','acabados provisionales',detalle,'DGC · Trigo '+('9' if i==552 else '2'),'13/04/2015','consulta de contraste, original sin redistribuir','Verificar los saltos de cornisa, apoyos y posiciones del mobiliario.']
    if (root.parent/'Trigo/Oeste_ensayo.glb').exists():
        for i,j in [(547,0),(544,6),(545,3)]:
            if i==547:
                num=3
                obs='Puerta con rejería vertical y dos balconeras superpuestas.'
                detail='cables, placa del Trigo y bajante'
                note='Localización de meseta y acceso por comprobar.'
            else:
                num=4
                obs='Alzado conjunto de 0544 y 0545 con tres huecos en PB, dos en la primera planta y tres en la segunda.'
                detail='toldo y cierre ciego'
                note='Reparto entre partes y encuentro con el cuerpo bajo del 5 por comprobar.'
            special[i,j]=[obs,'según datos de 2025','revoco, madera y metal','acabados provisionales',detail,'DGC · Trigo '+str(num),'13/04/2015','consulta de contraste, original sin redistribuir',note]
    if (root.parent/'Subida/Fernan_ensayo.glb').exists():
        for i,j,num in [(508,4,3),(509,5,1)]:
            obs='Tres vanos bajos con rejilla de ventilación y dos huecos en cada piso superior.' if i==508 else 'Arco y reja, balcón y paño estrecho con antepecho, dos ventanas altas.'
            detail='balcón y escalones de acceso particular' if i==508 else 'portal curvo y relieve'
            special[i,j]=[obs,'estimación sobre 2025','revoco, piedra y madera','acabado provisional',detail,'DGC · Fernán González '+str(num),'13/04/2015','consulta de contraste, original sin redistribuir','El nombre de la dirección difiere del eje candidato. Corroborar el acceso y la posición de cada hueco.']
    for k in [(535,2),(534,0)]:
        if k in special:special[k][6]='DGC 13/04/2015 y toma municipal sin fechar'
    if (root/'Santos_ensayo.glb').exists():
        for row in read(root/'Santos_ensayo.json')['tramos']:
            i,j=int(row['tramo'][1:5]),int(row['tramo'][-3:])
            photo='ecce.jpg · Borjaanimal';date='08/10/2017';lic='CC BY-SA 4.0';detail='cables y bajante'
            tone='revoco crema y madera oscura';assembly='revoco, piedra y madera'
            eaves='según vuelo de 2025'
            if (i,j) in [(583,3),(583,4),(590,1)]:
                photo='azogue2025.jpg · Jl FilpoC';date='18/02/2025';tone='piedra ocre y cal';assembly='mampostería, hierro y revoco'
                detail='fuente, papelera y tendidos' if i==590 else 'tendidos'
            if (i,j)==(590,11):
                photo='galería municipal de murallas 08';date='sin datar';lic='solo consulta';detail='ménsulas y barandilla'
            if (i,j) in [(590,5),(590,6),(587,2)]:
                photo='DGC · comprobación exterior de Santos Justo y Pastor '+('2A' if i==587 else '2')
                date='13/04/2015';lic='consulta de contraste, original sin redistribuir';detail='tendidos y rejería'
                if j==6:detail='bancos, escalera, maceteros y balcón'
                if i==587:eaves='cota de ensayo pendiente de medir'
            if i==582:detail='contacto del muro y terraza por resolver'
            notes='Levantamiento de alero y vuelos en calle pendiente. Aberturas parciales y colocación aproximada.'
            if j==1:notes='La posición propuesta de la fuente dista 2,50 m del nodo OSM. Comprobar la cota del frente y la ubicación del mobiliario.'
            special[i,j]=[row['alcance'],eaves,assembly,tone,detail,photo,date,lic,notes]
    # En el retorno estrecho F0590-00-004 la línea de visión XY corta la proyección
    # de la bóveda. La propia vista de 2017 confirma el testero y el portal.
    special[591,4][5:8]=['azogue2025.jpg · Jl FilpoC y galería municipal de murallas 08','18/02/2025 y toma municipal sin fechar','CC BY-SA 4.0 y consulta municipal']
    special[591,4][8]='Posición y cota exploradas en control_restitucion.json. Falta medir ambas bocas.'
    special[591,1][6:8]=['08/10/2017','CC BY-SA 4.0']
    grupos=[
    ('Soportales',[(832,4)],5,'Tres arcos y dos plantas de tres balconeras.','vuelo, soportes y quiosco'),
    ('Soportales',[(831,3)],6,'Dos arcos y dos plantas de dos balconeras.','soportes y vuelo'),
    ('Soportales',[(829,1)],7,'Dos arcos, con dos balconeras por piso en dos plantas.','vuelo y soportes'),
    ('Soportales',[(830,0)],7,'En el plano del fondo, hueco alto y acceso lateral parcial.','trasdós de la galería'),
    ('Este9',[(797,1)],8,'Tres pisos de un vano sobre un hueco de PB parcialmente oculto.','testero y farol'),
    ('Este9',[(797,0)],8,'Dos vanos en cada uno de cuatro niveles.','balcones y carpintería'),
    ('Este9',[(798,3)],9,'Tres ejes en cuatro niveles.','balcones y carpintería'),
    ('Este11',[(799,0),(799,1),(800,2),(800,3)],10,'En el frente conjunto, tres ejes en cuatro niveles.','vuelos corridos y ménsulas'),
    ('Este11',[(801,5),(801,6)],11,'En el frente conjunto, dos huecos en PB y dos pisos altos más dos respiraderos.','peldaños y balcón'),
    ('Sur13',[(709,1),(707,1)],13,'En el conjunto, PB tres vanos y nivel alto con tres huecos y una ventilación.','banco y papelera en el conjunto'),
    ('Sur13',[(710,3),(713,3),(711,2)],13,'En el conjunto, PB dos huecos y nivel superior con dos vanos y dos respiraderos.','cambio de cota de cornisa'),
    ('Sur15',[(807,3)],15,'PB dos huecos. En los pisos superiores uno, dos y dos.','señales y balconeras'),
    ('Sur15',[(808,1)],14,'Cuatro plantas de dos vanos por nivel.','balconeras'),
    ('Sur16',[(806,2)],16,'En los dos paños, PB seis huecos y en altura cuatro, cinco más una ventilación y cinco.','miradores cerrados'),
    ('Sur17',[(805,2)],17,'PB un hueco, uno en el primer piso y dos en el segundo.','esquina'),
    ('Sur17',[(805,1),(804,1),(804,2),(803,1),(802,2)],17,'En el conjunto, PB dos vanos y niveles altos de uno, uno y dos.','retranqueo de encuentro'),
    ('Sur18',[(762,2)],18,'PB oculta con dos apoyos aparentes. Dos huecos por nivel en dos pisos altos.','esgrafiado y apoyo de galería')]
    plaza=set()
    for study,edges,num,desc,detail in grupos:
        if not (ref/(study+'_ensayo.glb')).exists():continue
        src='DGC · consulta exterior de España '+str(num)
        date='13/04/2015' if num<12 else '14/04/2015'
        lic='consulta de contraste, original sin redistribuir'
        limit='Comprobar el reparto entre parcelas, rasante independiente en cada hueco y materiales exteriores.'
        if num in [5,6,7,8]:
            src+=' y plaza2015.jpg · Luis Rogelio HM';date+=' y 31/10/2015';lic+=' y CC BY-SA 4.0'
        if num in [5,6,7]:limit='Sin retornos de suelo bajo soportales. Comprobar retranqueo, anchura, vuelo y cotas de apoyo.'
        if num==18:
            src+=' y sur19.jpg · Luis Rogelio HM';date='sin EXIF y 30/08/2009';lic+=' y CC BY-SA 4.0'
            limit='Toma parcial. Sin huecos de planta baja visibles. Encuentro con portal 19 y posición de los pilares sin comprobar.'
        for edge in edges:
            special[edge]=[desc,'cubierta de ensayo según datos de 2025','piedra, revoco y carpintería','acabado provisional',detail,src,date,lic,limit]
            plaza.add(edge)
    return plaza
