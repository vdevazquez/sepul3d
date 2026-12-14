"""Marcas en la imagen original de Rastrojo, 11/10/2025, 4000 x 2252. CC BY-SA 4.0.
Ejes u hacia la derecha y v hacia abajo desde el borde del fotograma.
s recorre la fachada de izquierda a derecha. d es positivo hacia la plaza.
"""
import numpy as np
# Orden IT, DT, DB, IB. Una sección cubierta por barandilla se prolonga hasta el borde del umbral.
# Se conserva la geometría 3D del juego. Estas lecturas de comprobación no sustituyen Trigo.csv.
vanos=[
    [(475,1359),(764,1354),(730,1871),(455,1878)],
    [(1131,1347),(1407,1344),(1395,1849),(1116,1859)],
    [(1759,1338),(2162,1334),(2175,2006),(1757,2016)],
    [(2499,1330),(2755,1332),(2789,1815),(2519,1819)],
    [(3085,1331),(3342,1329),(3398,1813),(3113,1815)],
    [(552,487),(824,493),(784,1121),(507,1125)],
    [(1168,504),(1428,509),(1416,1121),(1147,1122)],
    [(1796,514),(2113,517),(2123,1090),(1794,1090)],
    [(2457,517),(2699,519),(2738,1116),(2484,1117)],
    [(3011,520),(3254,523),(3306,1113),(3056,1113)]
]
# IT/DT/DB/IB del vano alto central. El tablero del balcón oculta ambos vértices inferiores.
ocultos={30,31}
ejes=[1.945,4.534,7.358,10.158,12.713]
anchos=[[1.095,1.088,1.678,1.106,1.182],[1.132,1.109,1.402,1.104,1.124]]
canalon=[(158,172),(300,174),(600,183),(925,198),(1200,208),(1550,220),(1800,229),
         (2100,236),(2400,241),(2700,244),(3000,245),(3300,246),(3500,245),(3663,246)]
def contornos(W,asientos):
    R=[]
    def f(clase,etiqueta,abscisa,d,h,u,v,peso,nota=''):
        R.append(dict(grupo=clase,nombre=etiqueta,sdz_m=[abscisa,d,77.2+h],uv_4000=[u,v],
                      incertidumbre_px=peso,observacion=nota))
    def pareja(cl,nom,sdz0,sdz1,a,b,peso,nota=''):
        for i,(sdz,uv)in enumerate([(sdz0,a),(sdz1,b)]):
            f(cl,nom+('_I'if not i else '_D'),*sdz,*uv,peso,nota)
    C=ejes[2]
    pareja('canalon','centro_extremo',(-.03,.264,7.539),(W+.034,.264,7.539),
        canalon[0],canalon[-1],11,'Centro de la tapa en el empalme o extremo visible.')
    pareja('canalon','emboque',(.167,.279,7.538),(W-.17,.279,7.538),
        (209,177),(3571,245),10,'Eje de bajante prolongado a la mitad del canalón.')
    pareja('canalon','codo',(.167,.091,7.18),(W-.17,.091,7.18),
        (246,313),(3519,385),11,'Cambio entre tramo acodado y vertical.')
    pareja('bajantes','codo_bajo',(.167,.192,3.455),(W-.17,.192,3.455),
        (146,1156),(3621,1157),10,'Codo junto a la línea del balcón, afectado por cajas técnicas.')
    pareja('faroles','coronacion',(3.217,.563,3.798),(11.484,.563,3.798),
        (922,1037),(2972,1039),7,'Primer borde oscuro de la tapa.')
    pareja('faroles','centro_cubierta',(3.217,.563,3.593),(11.484,.563,3.593),
        (917,1103),(2981,1103),9,'Centro aparente de las esquinas de la cubierta.')
    pareja('faroles','apoyo_inferior',(3.217,.084,2.788),(11.484,.084,2.788),
        (965,1330),(2930,1313),7,'Extremo inferior de la ménsula junto a la pared.')
    pareja('balcon','pasamanos',(C-1.373,.757,4.878),(C+1.373,.757,4.878),
        (1619,839),(2330,840),10,'Esquina prolongada al eje del montante tras las banderas.')
    pareja('balcon','borde_superior',(C-1.494,.84,3.838),(C+1.494,.84,3.838),
        (1595,1091),(2348,1090),6,'Extremos delanteros del canto superior.')
    pareja('balcon','borde_inferior',(C-1.483,.805,3.46),(C+1.483,.805,3.46),
        (1604,1167),(2339,1163),8,'Rincones de la faja inferior sobre el intradós.')
    pareja('balcon','pie_mensula',(C-1.295,.16,2.61),(C+1.295,.16,2.61),
        (1648,1393),(2281,1386),8,'Medio del arranque labrado.')
    pareja('heraldica','sup_escudo',(C-1.472,.052,6.11),(C+1.472,.052,6.11),
        (1608,586),(2293,589),8,'Mitad de la arista sin leer el blasón.')
    pareja('heraldica','inf_escudo',(C-1.472,.052,5.151),(C+1.472,.052,5.151),
        (1608,815),(2293,818),10,'El paño de la bandera puede ocultar la punta.')
    pareja('asientos','asiento',(3.237,.395,asientos[0]+.492),(11.474,.392,asientos[1]+.492),
        (946,1956),(3014,1910),9,'Mitad del plano de asiento y no del frente de la pieza.')
    pareja('jardineras','labio',(5.319,.69,asientos[2]+.573),(9.287,.704,asientos[3]+.573),
        (1481,1963),(2472,1941),9,'Centro aparente de la elipse en la arista superior.')
    pareja('tiestos','maceta',(C-1.104,.523,4.109),(C+1.104,.523,4.109),
        (1670,1022),(2260,1023),12,'Bocas detrás de la baranda, ocultación parcial.')
    for j,(x,z,u,v) in enumerate([(C-1.355,6.679,1632,397),(C,6.862,1868,342),(C+1.355,6.662,2294,376)]):
        f('mastiles','asta_'+('I','C','D')[j],x-.107,.959,z+.037,u,v,13,'Tapa del asta. La inclinación y la sujeción son provisionales.')
    for j in (0,1,3,4):
        x,w=ejes[j],anchos[1][j]-.045
        a,b=[((524,887),(797,890)),((1156,893),(1421,895)),None,((2476,896),(2720,895)),((3042,895),(3287,896))][j]
        pareja('barandillas','reja_'+str(j+1),(x-w*.5-.02,.027,4.686),(x+w*.5+.02,.027,4.686),
            a,b,6,'Eje del pasamanos sobre las jambas.')
    return R
