"""Portal 16. Dos alzados de ritmo distinto, una huella DGC, cubierta contrastada por partes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_plaza import *
s,M,camaras=preparar('Dos miradores con cerramiento. Plaza de España 16','Sur16_ensayo',(97,-41,79),
    'DGC 40227, 0806. PNOA LiDAR 13/09/2025. Datos geométricos de estudio. Contraste institucional en consulta privada. Ver LEEME.md.',
    (97,-41),[('Cambios de alineación',(101.524,-30.618),(100.623,-41.292,84.967),17.764),
    ('Los dos miradores',(91.842,-26.317),(93.766,-38.854,85.627),22.003),
    ('Vistas desde los soportales',(94.613,-26.231),(97.677,-40.783,85.294),21.581)])
planos=[(-.247526,-.604618,97.995332),(.216459,.517404,91.297835)]
caliza=col('e8dac0');dorado=col('e4c57f');pardo=col('b99a69')
faldones(M,806,planos,74.046,caliza,teja)
poly=contorno(806)
U=Frente(M,poly[3],poly[2]);l=9.27
U.box(.004,l-.005,-.098,.009,78.749,91.937,caliza)
U.box(l-.009,U.W-.001,-.083,.005,78.723,91.916,dorado)
U.box(.002,U.W-.005,-.111,-.024,78.641,80.295,scale(piedra,.83))
U.box(.008,l-.008,-.099,-.078,79.983,82.732,col('e8d8ae'))
# En el lienzo oriental las tres líneas de baldosas voladas siguen tres bandas de ecos.
for j,x in enumerate([1.574,4.61,7.619]):
    U.vano(x,[1.384,1.51,1.399][j],[79.962,79.863,79.677][j],82.149,['escaparate','tablones','cristal'][j],piedra)
    if j==2:
        U.box(x-.399,x+.396,-.157,-.13,79.763,81.644,scale(madera,.809),'Madera')
        U.box(x-.273,x+.277,-.176,-.116,80.054,81.327,scale(vidrio,.581),'Cristal')
    for k,z in enumerate([82.973,85.949,88.983]):
        U.vano(x,1.241,z+.024,z+2.217,'doble',piedra,True)
        U.balcon(x-1.144,x+1.123,z,.936,False,0)
        U.box(x-.584,x+.578,-.155,-.139,z+.089,z+2.132,col('6b8876'),'Madera')
        for q in range(35):
            Z=z+.118+q*.056
            U.box(x-.577,x+.574,-.167,-.134,Z,Z+.013,col('465944'),'Madera')
        for X in [x-.947,x+.92]:U.box(X-.086,X+.086,-.823,-.096,z-.304,z-.176,dintel)
U.vano(.517,.392,86.084,86.654,'ventilacion',piedra)
U.box(.026,l-.021,-.408,-.047,91.757,91.869,tono)
U.box(.042,l-.014,-.337,-.033,91.852,92.049,piedra)
U.reja(.117,l-.23,-.196,92.052,.604,False)
U.tubo(.16,79.822,92.097);U.tubo(l-.084,79.489,92.048)
for z in [85.637,85.708]:
    U.pipe([(.003,-.128,z+.075),(2.351,-.134,z-.157),(4.008,-.122,z+.046),(l-.074,-.173,z+.091)],.014,forja,'Metal',6)
# Lienzo occidental. Dos miradores cerrados sobre cerrajería con ritmos y anchuras diferentes.
for j,x in enumerate([10.168,11.967,13.778]):
    U.vano(x,1.181,80.299,81.859,'escaparate',dintel)
    U.box(x-.475,x+.481,-.154,-.118,80.385,81.839,scale(col('98876a'),.88) if j!=2 else col('803a27'),'Madera')
    if j==2:
        U.box(x-.367,x+.376,-.227,-.134,80.764,81.589,metal,'Metal')
        U.box(x-.25,x+.263,-.246,-.127,80.914,81.499,col('535c64'),'Cristal')
        U.box(x-.21,x+.214,-.299,-.143,80.844,80.951,pizarra,'Metal')
def mirador(x,w,h,H,d,n):
    a=x-w*.5;b=x+w*.5
    U.balcon(a,b,h,d-.051,False,5 if n>5 else 0)
    U.box(a,b,-d-.014,-.113,h+.933,H,col('514e45'),'Metal')
    for j in range(n):
        X=a+.049+j*(w-.094)/n
        for k in range(3):
            z=h+.984+k*(H-h-1.023)/3
            U.box(X,X+(w-.094)/n-.041,-d-.039,-d+.004,z,z+(H-h-1.023)/3-.041,scale(col('8c9693'),M.r.uniform(.623,1.142)),'Cristal')
    for x0 in [a,b]:
        for j in range(2):
            for k in range(3):
                z=h+.982+k*(H-h-1.023)/3
                y=-d+.051+j*(d-.157)/2
                U.box(x0-.018,x0+.019,y,y+(d-.157)/2-.036,z,z+(H-h-1.023)/3-.041,scale(col('858c89'),M.r.uniform(.72,1.112)),'Cristal')
    U.box(a-.031,b+.033,-d-.088,-.086,H-.035,H+.038,forja,'Metal')
    U.box(a-.028,b+.031,-d-.071,-.081,h+.888,h+.953,forja,'Metal')
mirador(11.997,5.013,83.128,85.573,1.018,10)
mirador(11.805,1.684,85.937,88.434,.881,4)
for x,h,H,w in [(10.282,89.924,90.647,.412),(13.386,87.503,88.166,.379)]:
    U.vano(x,w,h,H,'escaparate',dintel)
U.vano(11.86,1.083,89.026,90.972,'doble',dintel,True,True)
U.box(l+.091,U.W-.002,-.155,-.005,91.854,92.014,piedra)
U.tubo(l+.113,79.371,92.033)
terminar(s,M,camaras,{'sustituye_visual':[806],'sobre_parte':[],
    'colision':'Huella DGC. Sin entrada ni obstáculos exentos.',
    'lados_m':[round(U.W,3)],'planos_z_local_en_50_menos31':planos,
    'limites':'Aproximación exterior de los cuerpos del portal 16. Revisar la línea de separación entre paños, los dos miradores, las instalaciones actuales y la barandilla alta. Se omiten marcas y rótulos.'})
