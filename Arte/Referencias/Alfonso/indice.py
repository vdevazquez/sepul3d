"""Abscisas de los edificios comprobados sobre los dos ejes de estudio.
El intervalo proyecta la fachada, sin atribuir a toda su longitud un pavimento visto en una sola vista.
"""
from pathlib import Path
import csv,json,sys,numpy as np
from shapely.geometry import LineString,Point
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
A=D.parents[1]
sys.path.insert(0,str(A/'Calzada'))
from lectura import proj
def read(f):return json.loads(f.read_text(encoding='utf-8'))
P=read(A.parent/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
V=read(A/'Calles/Atributos_OSM.json')['vias']
alf=LineString(next(k['xy']for k in V if k['id']==32451179))
control={
1:('Hiladas oscuras entrelazadas. Banda rosada y losa clara con registro cuadrado.','alta'),
2:('Franja clara al pie de terraza. Oscuro en calzada. El contraste de juntas es insuficiente.','parcial'),
3:('Piezas oscuras en curva y línea transversal clara. Banda más estrecha a pie de fachada.','alta'),
4:('Piezas oscuras a matajunta, tapa en calzada y una segunda junto al encintado. Losas al pie.','alta'),
5:('Rejilla redonda junto a la vía y línea blanca acodada de una antigua marca. Banda clara.','parcial'),
6:('Franja clara con huella de escalón. La parte visible de calzada no determina el material.','parcial'),
8:('Hiladas de pequeñas piezas oscuras. Borde claro en dos tonos. Escalón ante la puerta.','alta'),
9:('Encuadre del exterior alto. El muro bajo y el cambio en la curva se observan en la toma de 2008.','insuficiente'),
10:('Corte bajo de fachada. La calzada queda sin detalle.','insuficiente'),
12:('Piezas oscuras en aproximación a la curva. Banda clara con borde cálido que gira con la esquina.','alta')}
def rango(c,b=True):
    i,j=int(c[1:5]),int(c[-3:]);z=P[i][1][0]
    L=np.linspace(z[j],z[(j+1)%len(z)],60)
    if b:s,v=proj(L)
    else:
        s=np.array([alf.project(Point(q))for q in L])
        v=np.array([alf.distance(Point(q))for q in L])
    return [round(float(i),2)for i in [min(s),max(s),np.median(v)]]
def escribir(destino):
    with Path(destino).open('w',encoding='utf-8-sig',newline='')as g:
        w=csv.writer(g,delimiter=';')
        w.writerow(['via_OSM','portal','arista','s_inicio_arista_m','s_fin_arista_m','v_mediana_izquierda_m','fecha_exterior_DGC','hechos_visibles','lectura_del_despiece_en_calzada'])
        with (A/'Geometria/Barbacana/Tramos.csv').open(encoding='utf-8-sig')as f:
            for item in csv.DictReader(f,delimiter=';'):
                i=int(item['numero']);c=item['id']
                if c=='F0538-00-002':continue
                w.writerow([32451172,i,c,*rango(c),item['fecha_EXIF'],*control[i]])
        for c,st in [('F0556-00-006','Toma frontal del número 1. Primer plano tapado. La placa se distingue sobre el acceso izquierdo.'),('F0554-00-005','Fondo del patio. Solo asoma parte del tramo superior. Sin pavimento de portal reconocible.')]:
            w.writerow([32451179,1,c,*rango(c,False),'14/04/2015',st,'insuficiente'])
if __name__=='__main__':escribir(sys.argv[1] if len(sys.argv)>1 else D/'Indice.csv')
