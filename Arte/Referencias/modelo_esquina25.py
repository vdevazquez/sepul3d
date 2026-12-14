"""Inmueble de la esquina de Plaza de España y Trigo. Tres faldones sobre DGC y dos alzados."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_plaza import *
s,M,camaras=preparar('Encuentro de las dos plazas','Esquina25_ensayo',(50,-30,79),
    'DGC 40227, Partes 0747–0750. Vuelo LiDAR 13/09/2025. Datos geométricos de estudio. Contraste institucional en consulta privada. Ver LEEME.md.',
    (49,-30),[('Desde la Plaza del Trigo',(35.66,-24.95),(47.35,-29.95,81.397),28.45),
    ('Bajo el reloj',(51.475,-16.747),(52.49,-26.02,82.176),30.51),
    ('En el giro hacia Barbacana',(41.45,-17.678),(49.906,-28.519,81.846),25.794)])
# Las pendientes se expresan respecto al punto local (50,−31).
planos=[(.158043,.323004,87.652995),(.486188,-.333148,87.37593),(-.108489,-.381255,88.180252)]
for i in [747,748,750]:faldones(M,i,planos,72.754,cal,teja)
a,b,c=contorno(750)[3],contorno(750)[2],contorno(747)[1]
E=Frente(M,a,b);T=Frente(M,b,c)
# El lienzo del Trigo cruza cuatro segmentos con pequeños desvíos de alineación.
dorado=col('d6ac6c');arena=col('ddd1af');granito=col('aa9478')
E.box(0,E.W,-.09,.025,76.8,82.192,arena)
E.box(0,E.W,-.087,.025,82.192,85.621,cal)
E.vano(.993,1.071,79.419,81.742,'cristal',arena)
E.vano(2.799,1.474,79.936,81.742,'escaparate',arena)
E.vano(2.431,1.579,83.067,85.134,'doble',dintel,True)
E.balcon(.426,4.337,83.061,.709,False,3)
E.aplique(4.461,84.907)
E.alero(85.611)
E.tubo(.089,78.667,85.643)
E.tubo(E.W-.081,78.18,85.612)
for z in [82.312,82.38]:E.pipe([(.042,-.13,z),(2.123,-.154,z-.074),(4.924,-.17,z+.037)],.021,metal,'Metal',6)
for i in range(8):
    z=82.269+.399*i
    E.box(4.523-.083*(i%2),4.929,-.106,-.039,z,z+.392,scale(dintel,M.r.uniform(.75,.99)))
E.box(.0,E.W,-.164,-.062,82.006,82.094,piedra)
E.box(.0,E.W,-.138,-.053,82.094,82.172,tono)
muebles=[]
for j in range(3):
    E.box(.236,1.875,-.449-.281*j,-.036,78.763,79.416-.139*j,scale(arena,M.r.uniform(.79,.99)))
muebles.append(E.caja(1.055,-.543,1.639,.951,.437))
h=E.suelo(4.139,-.353)
for x in [3.661,4.625]:E.box(x-.112,x+.112,-.506,-.165,E.suelo(x,-.354)-.103,h+.353,granito)
E.box(3.488,4.792,-.595,-.143,h+.342,h+.471,granito)
muebles.append(E.caja(4.14,-.369,1.31,.452,.47))
# Paño de acceso desde Trigo, huecos a cotas diferentes a lo largo del declive.
T.box(.006,T.W-.014,-.091,.02,76.925,85.451,dorado)
T.box(.006,6.785,-.102,-.017,77.01,82.141,col('dfbe8a'))
for x in (1.884,4.592):T.vano(x,1.221,79.493,81.689,'cristal',dorado,False,True)
T.vano(3.227,1.399,78.651,79.027,'ventilacion',dorado)
T.vano(3.139,.953,82.656,84.618,'doble',dorado,False,True)
T.vano(6.046,.319,84.063,84.852,'ventilacion',dorado)
T.vano(9.658,.74,83.179,84.143,'tablones',dorado)
T.vano(9.461,1.029,80.336,81.942,'cristal',dintel)
for k in range(7):
    x=9.027+.138*k
    T.cyl((x,-.217,80.35),(x,-.217,81.937),.015,metal,'Metal',6)
for z in [80.416,81.356,81.874]:T.box(8.887,10.03,-.239,-.143,z-.016,z+.016,metal,'Metal')
T.vano(8.235,.734,77.967,80.265,'tablones',dorado)
T.vano(10.591,.954,77.861,79.983,'tablones',dintel)
T.box(1.249,5.808,-.125,-.077,82.053,82.421,scale(tono,.94))
T.alero(85.459,.282)
T.tubo(.093,78.31,85.43)
T.tubo(T.W-.209,77.445,85.421)
for x in [.235+k*.429 for k in range(27)]:T.box(x-.051,x+.051,-.32,-.069,85.199,85.349,viga,'Madera')
for z in [82.286,82.401]:T.pipe([(.06,-.178,z),(2.311,-.136,z-.149),(6.442,-.137,z-.212),(9.113,-.128,z-.155),(11.442,-.14,z-.289)],.013,forja,'Metal',5)
for x in [9.47,11.284]:
    y=-.511;h=T.suelo(x,y)
    T.box(x-.291,x+.291,y-.241,y+.241,h-.064,h+.419,arena)
    T.box(x-.253,x+.253,y-.221,y+.221,h+.405,h+.433,col('544435'))
    for i in range(69):
        ang=tau*M.r.random();R=M.r.uniform(.081,.223)
        T.cyl((x,y,h+.413),(x+R*cos(ang),y+R*sin(ang),h+M.r.uniform(.649,1.042)-R*.352),.053,scale(col('465431'),M.r.uniform(.54,1.38)),'Hoja',6,.024)
    muebles.append(T.caja(x,y,.596,.492,.977))
(aqui/'mobiliario_esquina25.json').write_text(json.dumps(muebles,indent=2),encoding='utf-8')
terminar(s,M,camaras,{'sustituye_visual':[747,748,750],'sobre_parte':[749],'requiere':'Casco_2025.glb',
    'mobiliario':'mobiliario_esquina25.json','colision':'Huella DGC, banco, escalones privados y dos jardineras de estudio.',
    'lados_m':[round(E.W,3),round(T.W,3)],'planos_z_local_en_50_menos31':planos,
    'limites':'Lectura de alzados del giro, sin continuidad de testero sur ni interior. Encuadre parcial del balcón, sin rótulos ni marcas. Confirmar escalones, vanos y mobiliario.'})
