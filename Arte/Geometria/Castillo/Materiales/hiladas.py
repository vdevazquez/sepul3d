"""Traslada la lectura de tendeles de 0540 a la fachada del estudio.
No asigna por sí sola el material ni consume fotografías.
"""
from pathlib import Path
import numpy as np
from observacion import D,G,leer,sha,n,guardar,reproyectar,plano
# Para cada banda el primer valor es la fila superior del tramo, en el
# original frontal de 2672 × 2809 de Jl FilpoC. La segunda es la fila siguiente.
# Los pares restantes son intervalos visibles con llagas intermedias aproximadas.
# Se omiten redes, huecos, balcones y zonas sin continuidad discernible.
lectura={
 'PB':[
 (1810,1860,[[236,373,444,578,628,717,819],[874,925,1041,1091],[1441,1551,1602,1670,1748,1809],[1987,2074,2140]]),
 (1860,1916,[[235,320,442,491,554],[835,903,947,1057],[1448,1537,1599,1665,1756,1841,1994,2079]]),
 (1916,1968,[[221,292,358,452,516],[836,910,973,1057],[1617,1671,1738,1788]]),
 (1968,2017,[[226,313,365,442,506],[827,919,962,1030],[1775,1830]]),
 (2017,2069,[[226,301,357,442,496],[851,930,993,1031],[1766,1831]]),
 (2069,2125,[[232,282,360,451,497],[851,915],[1626,1685,1732,1776]]),
 (2125,2186,[[229,268,334,389,459,504],[837,913],[1625,1661,1713,1773]]),
 (2186,2241,[[229,308,380,453,529,621,738,830,909,966,1033],[1627,1698,1801]]),
 (2241,2294,[[220,327,398,504,579,683,756,822,910,1026],[1634,1727,1803,1881,1964,2022,2081]]),
 (2294,2353,[[225,258,347,427,511,601,696,800,875,949,1030],[1642,1719,1816,1889,1953,2014,2075]]),
 (2353,2414,[[218,358,444,561,676,788,895,1027],[1534,1629,1711,1812,1957,2050]])],
 'P1':[
 (1314,1360,[[306,406,471,536],[912,974,1065,1102],[1487,1578,1663]]),
 (1360,1412,[[289,375,438,528],[916,970,1031,1100],[1492,1598,1676],[2064,2131]]),
 (1412,1468,[[288,349,448,516],[913,965,1038,1101],[1492,1575,1644,1676],[2061,2136]]),
 (1468,1510,[[284,384,457,529],[917,991,1052,1092],[1502,1585,1674]])],
 'P2':[
 (930,983,[[302,398,514,609],[936,1068,1181],[1436,1494,1551,1636,1705],[1990,2053,2124]]),
 (983,1037,[[304,374,490,588,617],[923,1037,1122,1180],[1452,1525,1627,1696],[1995,2058,2126]]),
 (1037,1089,[[294,369,466],[899,954,1046,1108],[1640,1703],[2081,2128]]),
 (1089,1148,[[291,381,462],[858,906,952],[1626,1652,1719],[2089,2130]]),
 (1148,1194,[[288,368,453],[872,907,942],[1645,1693,1728]]),
 (1194,1234,[[294,362,454],[861,930,997],[1685,1785,1897,1986]]),
 (1234,1261,[[293,386,444],[651,698,734,790,831,891,934],[1661,1709,1793,1843,1920,1983]])]}
def ajuste():
    fuente=G.parent/'Referencias/Contraste_F01.json'
    portal=D.parent/'Portal1/Lectura.json'
    f=leer(portal)['fotos']
    h=plano('regidor',f,leer(fuente)['plano_0540'])
    filas={}
    for sector,items in lectura.items():
        tamaños=[];tramos=[]
        for y1,y2,intervalos in items:
            cajas=[]
            for xs in intervalos:
                # Dos puntos por tendel para conservar la pendiente aparente.
                alto=reproyectar(h,[(xs[0],y1),(xs[-1],y1)])[:,1]
                bajo=reproyectar(h,[(xs[0],y2),(xs[-1],y2)])[:,1]
                uds=reproyectar(h,[(x,(y1+y2)*.5)for x in xs])[:,0]
                assert np.all(np.diff(uds)>.1)
                # Omitir los intervalos extremos, a veces interrumpidos por un vano.
                if len(xs)>3:tamaños.extend(np.diff(uds)[1:-1])
                cajas.append(dict(alto_m=n(alto),bajo_m=n(bajo),cambio_u_m=n(uds)))
            tramos.append(cajas)
        altura=[]
        for cajas in tramos:
            altura.append(np.median([np.mean(np.subtract(q['alto_m'],q['bajo_m'])) for q in cajas]))
        filas[sector]=dict(lectura_px=items,tramos=tramos,alto_p10_mediana_p90_m=n(np.percentile(altura,[10,50,90])),
                           largos_interiores=len(tamaños),largo_p10_mediana_p90_m=n(np.percentile(tamaños,[10,50,90])))
    return dict(credito='Interpretación de Fachada de la Casa del Regidor, Jl FilpoC, 18/02/2025, CC BY-SA 4.0.',
      metodo='Se anota la fila central de cada tendel discernible y los límites longitudinales de cada franja, con llagas cuando se distinguen. Las lecturas de una misma cota general comparten fila en la imagen. Se proyecta cada extremo al plano medido en F01. En el patrón se representan las bandas de lectura, con menor contraste en las áreas sin dato.',
      limites='Hipótesis de despiece. Los extremos de intervalo también pueden ser límites del paño observado. Se omiten las piezas ocultas. La actividad de la junta y la pendiente no se han medido. La diferencia entre dos filas próximas puede incluir más de una hilada.',
      original=f['regidor']['original_sha256'],sha256={p.relative_to(G.parent).as_posix():sha(p) for p in (portal,fuente,Path(__file__))},plantas=filas)
if __name__=='__main__':
    d=ajuste()
    guardar(D/'Hiladas.json',d)
    for k,t in d['plantas'].items():print(k,len(t['tramos']),t['alto_p10_mediana_p90_m'],t['largos_interiores'],t['largo_p10_mediana_p90_m'])
