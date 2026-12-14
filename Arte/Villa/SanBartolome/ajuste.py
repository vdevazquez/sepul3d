"""Faldones comunes de los números 19 a 23 de San Bartolomé.
python Arte/Villa/SanBartolome/ajuste.py puntos.npy
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cuerpos import *
from scipy.optimize import least_squares
from superficie import separacion,validation
from envolvente import distancia3d
from camaras import calcular

ids=[1019,1020,1021,1022]
pol=unary_union([huella(i)for i in ids])
def ajuste(A):
    return least_squares(lambda c:dos(c,A)-A[:,2],[95.08,-.012,.42,95.08,-.011,-.44],loss='cauchy',f_scale=.07).x
def dos(c,p):
    x,y=p[:,:2].T;x=x-277;y=y+47.8
    return np.minimum(c[0]+x*c[1]+y*c[2],c[3]+x*c[4]+y*c[5])
def medir(ruta):
    A=muestra(ruta,pol)
    t,b,v=separacion(1019,A)
    c=ajuste(A[t])
    def eje(x):
        return x, (c[3]-c[0]+(c[4]-c[1])*(x-277))/(c[2]-c[5])-47.8
    linea=LineString([eje(259),eje(301)])
    cuerpos=cubierta(pol,lambda p:dos(c,p),[linea])
    nivel=82.90
    anterior=original(A[v],ids)
    vert=validation(np.array(cuerpos['puntos']),np.array(cuerpos['tri']),A)
    assert np.max(abs(vert-abs(A[:,2]-dos(c,A))))<.000005
    xyz=triangulos(cuerpos,nivel)
    separa=distancia3d(xyz,A[v])
    eje3=np.array(pol.intersection(linea).coords)
    coef=dict(origen_EN=[277,-47.8],plano_sur=c[:3].round(9).tolist(),plano_norte=c[3:].round(9).tolist(),
        cumbrera=np.c_[eje3,dos(c,eje3)].round(6).tolist())
    balance=dict(ajuste=len(t),control=stats(vert[b]),prueba=stats(vert[v]),todos=stats(vert),
        comparativa_misma_prueba=anterior,prueba_distancia_3d_m=stats(separa),
        punto_mayor_discrepancia_vertical_m=A[v][np.argmax(vert[v])].round(3).tolist(),
        aviso='Misma muestra espacial. Las dos partes de la capa previa se ajustaron con otra partición. La selección manual de familia de cubierta conoce la sección general. No es una validación de campo.')
    meta=dict(origen=[437250,4572050,900],EPSG=25830,partes=ids,area_m2=round(pol.area,4),
      fuente='DGC INSPIRE Edificios y Direcciones 40227. Vuelo PNOA 2025 según Arte/Villa/Muestras.json. Clase 6, más de 20 cm dentro de la envolvente conjunta. No se eliminan discrepancias en las estadísticas.',
      exteriores_consulta_sin_copia=[
        [19,'62399bcecaee826f2285a976e4304705ad161db4031e6048204c5355556c2649'],
        [21,'339401bc97f4cad329fd8c860fe45a2f0d6ff74387e61ea0bb76abdaddeab00d'],
        [23,'ee289a7809b6bc65d73fdb11d55e888fab5cf6e347720fa3479f2631c3a0c262']],
      estado='Ensayo. Dos ficheros con edición en abril de 2015. Fotos sin garantía de vigencia. Se ha leído FIGON ZUTE MENOR en dos testeros. No se infiere que el establecimiento siga abierto.',
      limites='Huecos, colocación de cables, aplacados, aleros, encuentros, chimeneas y colores por interpretación. Sin completar el alzado sur. No se han medido interiores ni grueso de muro.',
      planos=coef,pruebas_m=balance,camaras=calcular(),base=nivel,malla=cuerpos)
    # Sentido desde la calle. x en metros desde la esquina izquierda.
    A=[p for p in pol.exterior.coords][:-1]
    porE=sorted([p for p in A if p[1]>-45],reverse=True)
    sur=sorted([p for p in A if p[1]<-52])
    O=[porE[-1],sur[0]];E=[sur[-1],(293.56,-50.19),porE[0]]
    def norte(e):
        return LineString(porE).project(Point(e,np.interp(e,*np.array(porE[::-1]).T)))
    fachadas={
        'O':[O,[['puerta',2.92,84.73,1.31,1.845,.215],
               ['reja',2.76,87.595,.68,.776,.24],
               ['balcon',2.80,89.22,1.24,2.067,.164],
               ['desvan',4.49,93.035,.688,.857,.212],
               ['reja',7.05,85.64,.681,.955,.208],
               ['reja',7.005,87.365,.638,.855,.235],
               ['ventana',6.98,90.315,.802,.974,.211]]],
        'E':[E,[['cochera',6.344,86.397,2.035,2.264,.184],
            ['oculto',3.722,86.623,.77,1.63,.19],
            ['reja',3.775,90.123,.632,.99,.238],
            ['reja',5.38,90.141,.665,.971,.225]]],
        'N':[porE,[['puerta',norte(278.397),85.072,1.17,2.385,.261],
            ['balcon',norte(278.411),89.22,1.285,2.589,.103],
            ['ventana',norte(275.613),90.540,.61,1.083,.174],
            ['balcon',norte(272.927),89.211,1.205,2.511,.113],
            ['postigo',norte(272.257),92.439,.396,.384,.155],
            ['reja',norte(272.325),86.112,.417,1.031,.235],
            ['ventana',norte(267.846),90.743,.701,1.104,.147],
            ['reja',norte(267.579),86.144,.464,1.073,.219],
            ['balcon',norte(288.816),89.169,1.213,2.418,.139],
            ['reja',norte(289.583),86.625,.436,1.101,.20],
            ['reja',norte(287.914),86.681,.402,1.123,.20]]],
        'S':[sur,[]]}
    meta['fachadas']=fachadas
    meta['cuerpo']=pared(cuerpos,nivel,fachadas)
    escribir(Path(__file__).with_name('Figon.json'),meta)
    print(coef,balance)
if __name__=='__main__':medir(sys.argv[1])
