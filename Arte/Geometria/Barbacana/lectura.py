"""Observaciones interpretadas de diez alzados de Barbacana. Sin textura fotográfica.
Las referencias internas de DGC son de abril de 2015. Se usan exclusivamente como
contraste de hechos visibles. Posiciones aproximadas para la maqueta, en metros.
"""
from pathlib import Path
import math,csv,json
root=Path(__file__).parent.resolve()
read=lambda p: json.loads(p.read_text(encoding="utf-8"))
reports={r['numero']:r for r in read(root.parent/'Techos/control_barbacana.json')}
dates={1:'13/04/2015',3:'13/04/2015',5:'13/04/2015'}
# Los códigos describen familias observadas. Las medidas internas de moldura y
# el despiece son recursos de lectura a distancia. Las fachadas no se replican.
descriptions={
1:['Sillería','caliza miel clara','PB dos puertas y ventana. Tres vanos por planta alta con balcón en el extremo.','bajante y cableado','El vano curvo pertenece al retorno. El encuentro de cubierta con el castillo queda sin resolver.'],
2:['Revoco, piedra y reja','ocre pálido','PB parcialmente oculta. Dos ejes altos con voladizos y dos huecos a distinto nivel debajo.','toldo, ménsulas, farol y terraza','Terraza con murete de 2015 y lona interpretados según retornos de 2025. Pendientes de medición en calle. Se omiten objetos sin apoyo y cartelería.'],
3:['Revoco, sillería y hierro','gris claro','PB tres puertas y dos ventanas. Dos filas con tres respiraderos y tres vanos mayores.','persianas, balcones y bajante','Fondo elevado superpuesto al cuerpo bajo. Fachada comercial sin rótulos ni interior.'],
4:['Revoco, piedra y forja','blanco cálido y verde','PB dos puertas y vano central en la zona legible. Dos ejes de balconeras.','persianas, farol y cajas de servicio','Extremo izquierdo parcial. Verificar el encuentro a 6 y el número total de ejes.'],
5:['Revoco y carpintería','amarillo tenue','PB dos puertas y reja. Cuatro ejes altos desiguales con galería en voladizo.','señal circular, bajante y mirador','La numeración se asocia a la parcela del quiebro. Extensión en el retorno por comprobar.'],
6:['Revoco y piedra','marfil','PB puerta y ventana con reja, extremo de otro vano. Dos balconeras en cada nivel superior.','esquinas, cables y cajas de servicio','Extremo derecho fuera de campo. Cuatro plantas DGC, tres niveles visibles desde la calle.'],
8:['Revoco y recercados','amarillo pálido','PB dos puertas y dos huecos con reja. Dos filas de dos balconeras y un vano.','persianas verdes, farol y rejas','Encuentro al 6 oculto. Cuatro plantas DGC y tres niveles sobre esta calle.'],
9:['Revoco, piedra y hierro','crema','Dos puertas a pie de calle. Dos huecos medianos y tres altos en la zona visible.','esquina, balcón, tendidos del muro','Foto parcial de la parcela 0584 y 0585. Estudio en el paño alto 0584. Extremo norte y muro contiguo por resolver.'],
10:['Revoco y piedra','crema con ocre','Seis ejes. Balcones dobles en primer piso y cuatro vuelos arriba.','farol, cableado y almohadillado','Parte superior parcialmente oculta y rasante oculta en el extremo derecho.'],
12:['Mampostería y revoco','piedra gris y crema','PB dos puertas y ventana. Una balconera, una ventana y un hueco de desván.','farol, tendidos, soporte y caja','Testero lateral y esquina en sombra. No se asigna un negocio.']}
by_edge={1:[1],2:[5,6],3:[4],4:[3],5:[1],6:[0],8:[7],9:[3],10:[5],12:[0]}
# Abscisas tentativas sobre el frente desde su extremo izquierdo, de cara al edificio.
# Las cifras tienen sentido constructivo dentro de la maqueta. No son mediciones de campo.
entries={
1:[('persiana',3.3,1.55,1.05,2.5),('puerta',5.65,1.13,0,2.8),('puerta',8.10,1.35,0,2.76),
   ('frances',3.40,.77,3.56,5.28),('frances',5.62,.77,3.56,5.30),('balcon',8.01,1.04,3.52,5.35),
   ('frances',3.40,.77,6.25,7.67),('frances',5.62,.77,6.25,7.67),('balcon',8.01,1.04,6.21,7.70)],
2:[('puerta',1.22,1.04,0,2.04),('reja',3.07,1.43,.30,1.73),('balconbajo',3.07,1.45,2.31,5.08),('portaloculto',7.56,1.70,2.10,5.06),
   ('balcon',3.06,1.40,5.87,8.19),('balcon',7.65,1.40,5.87,8.19),('balcon',3.06,1.40,9.16,11.38),('balcon',7.65,1.40,9.16,11.38)],
3:[('puerta',2.62,1.2,0,2.46),('puerta',4.90,1.16,0,2.46),('reja',6.62,.76,.98,2.46),('portal',8.30,1.27,0,2.52),('reja',10.10,.96,.98,2.46),
   ('ventanuco',1.93,.48,4.34,4.91),('ventanuco',3.46,.56,4.13,4.93),('ventanuco',4.97,.64,3.95,4.94),
   ('balcon',6.63,1.08,3.28,5.30),('frances',8.17,.92,3.45,5.30),('balcon',10.00,1.17,3.28,5.30),
   ('ventanuco',1.93,.48,7.13,7.69),('ventanuco',3.46,.56,6.90,7.69),('ventanuco',4.97,.64,6.72,7.69),
   ('balcon',6.63,1.08,6.03,7.99),('frances',8.17,.92,6.43,7.99),('balcon',10.00,1.17,6.03,7.99)],
4:[('puerta',2.78,1.25,0,2.57),('escaparate',5.14,1.48,.06,2.57),('puerta',7.31,1.26,0,2.57),
   ('frances',2.74,1.05,3.43,5.50),('frances',7.26,1.11,3.43,5.50),('balcon',2.74,1.05,6.47,8.43),('balcon',7.26,1.11,6.47,8.43)],
5:[('puerta',1.58,1.19,0,2.25),('reja',4.32,1.23,.85,2.28),('puerta',6.81,1.23,0,2.29),
   ('frances',.66,.58,2.90,4.39),('balcon',2.43,.88,2.75,4.45),('balcon',4.55,.91,2.75,4.45),('frances',6.85,.99,3.30,4.47),
   ('ventanuco',.66,.50,5.89,6.45),('frances',2.43,.88,5.18,6.92),('frances',4.55,.91,5.18,6.92),('mirador',6.85,1.09,5.23,6.93)],
6:[('puerta',1.65,1.19,0,2.47),('reja',3.96,1.42,.84,2.49),('frances',1.66,1.04,3.54,5.76),('frances',6.04,1.04,3.54,5.76),
   ('balcon',1.66,1.03,6.75,8.93),('balcon',6.04,1.03,6.75,8.93)],
8:[('puerta',1.08,1.18,0,2.57),('ventanuco',1.08,.44,2.84,3.35),('reja',4.29,1.07,1.13,2.63),('puerta',6.53,1.58,0,2.67),('reja',9.16,1.06,1.13,2.64),
   ('balcon',1.86,1.29,3.91,6.04),('ventana',4.45,1.01,4.50,6.04),('balcon',7.48,1.36,3.91,6.04),
   ('balcon',1.86,1.26,7.00,9.12),('ventana',4.45,.95,7.54,9.12),('balcon',7.48,1.36,7.00,9.12)],
9:[('puerta',4.05,1.55,0,2.47),('puerta',7.95,1.80,0,2.45),('balcon',4.05,1.12,3.21,5.40),('ventana',7.95,.85,4.30,5.41),
   ('ventanuco',2.53,.81,6.88,7.34),('frances',4.10,1.08,5.91,7.46),('ventana',7.95,.85,6.61,7.42)],
10:[('puerta',2.04,1.27,0,2.68),('reja',5.07,1.34,.88,2.72),('portal',8.14,1.63,0,2.78),('reja',11.24,1.35,.93,2.72),('puerta',14.21,1.30,0,2.68),('reja',17.42,1.40,.93,2.72),
    ('frances',2.04,1.17,3.99,6.47),('balcondoble',5.07,1.24,3.99,6.47),('balcondoble',8.14,1.22,3.99,6.47),('balcondoble',11.24,1.26,3.99,6.47),('balcondoble',14.21,1.26,3.99,6.47),('frances',17.42,1.24,3.99,6.47),
    ('frances',2.04,1.17,7.55,9.86),('balcon',5.07,1.24,7.55,9.86),('balcon',8.14,1.22,7.55,9.86),('balcon',11.24,1.26,7.55,9.86),('balcon',14.21,1.26,7.55,9.86),('frances',17.42,1.24,7.55,9.86)],
12:[('puerta',1.59,1.13,0,2.28),('puerta',3.46,1.39,0,2.37),('reja',6.13,.77,1.61,2.76),('balcon',2.36,1.09,3.50,5.72),('ventana',5.85,.94,4.78,5.82),('ventanuco',2.91,.73,6.11,6.70)]}
def data():
    yield (538,2),['PB puerta y dos balcones superpuestos en la vuelta hacia el castillo.','alero de 2025','piedra, madera y hierro','caliza cálida','vuelo y bajante','regidor.jpg, Jl FilpoC','18/02/2025','CC BY-SA 4.0','Falta comprobar el fondo tras el alero y el encuentro con el torreón.']
    yield (538,0),['Vano de medio punto con reja en el retorno inferior. Zona alta parcialmente visible.','proyección LiDAR','sillería','caliza cálida','caja de servicio, bajante','DGC · comprobación de aspecto en Barbacana 1','13/04/2015','consulta de contraste, original sin redistribuir','Posición del arco y límite del retorno a confirmar.']
    for k,z in reports.items():
        i=z['parte']
        for j in by_edge[k]:
            mat,tone,note,detail,limit=descriptions[k]
            if k==2 and j==6:note='Continuación del 2 hacia el 4. Portal inferior y prolongación de los dos pisos de balconeras.'
            origen='DGC · comprobación de aspecto en Barbacana '+str(k)
            fecha=dates.get(k,'14/04/2015')
            if k in (5,8,9,10,12):
                detail+=', número provisional'
                if k==5:
                    tone='blanco cálido provisional'
                    origen+=' y G. Herrero · El Adelantado'
                    fecha+=' y 26/09/2026'
                    limit='La fotografía reciente apunta a un revoco claro. Persistencia del portal, insignia y tono por confirmar.'
                if k==9:
                    note='Alzado conjunto con 0585. PB dos puertas visibles. Tres vanos en la planta central y cuatro arriba, incluido el de ventilación.'
                    detail='dos balcones, dos puertas, cableado y placa. El remate de la esquina pertenece a 0585.'
                    origen+=' y A. Blanco · El Pregonero · B9'
                    fecha+=' y 26/09/2026'
                    limit='PB oculta en el fondo. Comienza 3,575 m antes del quiebro catastral en la hipótesis del alero. La dirección DGC y la puerta con placa no coinciden.'
                if k==10:
                    detail+=', motivos de dintel'
                    limit+=' La cifra de la placa no se lee con precisión, se usa el número del frente.'
                if k==12:
                    detail+=', cableado alto y dos cajas'
                    limit+=' El cartel bajo el vuelo se deja sin texto.'
            yield (i,j),[note,'alero según LiDAR de 2025',mat,tone,detail,origen,fecha,'consulta de contraste, original sin redistribuir',limit]
if __name__=='__main__':
    with (root/'Tramos.csv').open('w',encoding='utf-8-sig',newline='') as f:
        c=csv.writer(f,delimiter=';')
        c.writerow('id numero fecha_EXIF fecha_consulta fuente limitacion'.split())
        for (i,j),d in data():
            source='DGC INSPIRE Edificios · documento enlazado desde ficha · solo hechos observados'
            if i in [532,584]:source+=' · contraste de septiembre de 2026 en Barbacana/Nueve/LEEME.md'
            if (i,j)==(538,2):source='regidor.jpg, Jl FilpoC, CC BY-SA 4.0'
            c.writerow([f'F{i:04d}-00-{j:03d}',next(k for k in reports if reports[k]['parte']==i),d[6].split(' y ')[0],'14/12/2026' if i in [532,584] or (i,j)==(538,2)else'13/12/2026',source,d[8]])
    for n,r in entries.items():
        assert all(x>0 and x-w/2>=0 and x+w/2<=reports[n]['ancho_m'] and h<H for t,x,w,h,H in r),n
    print('Fachadas',len(entries),'huecos completos o parciales de ensayo',sum(map(len,entries.values())))
