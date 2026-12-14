"""Ajuste de referencias públicas del Catastro del frente par de Alfonso VI.
Los puntos indican bordes o planos medibles. Se documenta aparte la proyección
aproximada de los huecos. No se distribuye ninguna fotografía de consulta.
"""
from alfonso import *
from vistas import camara,rayo,proyectar,ajustar,resolver,cruce
import vistas
# En píxeles desde el extremo superior izquierdo. Fachada DGC de 800 x 450.
guia2=[
 ([373,177],[53.46,-27.1,75.71],[5,4]),
 ([600,181],[53.88,-34.24,75.78],[6,4]),
 ([594,299],[53.71,-34.24,72.65],[8,6]),
 ([373,315],[53.26,-27.35,72.84],[9,8]),
 ([230,112],[45.73,-27.46,77.62],[4,4]),
 ([229,263],[45.70,-27.54,73.12],[4,7]),
 ([131,132],[36.79,-27.15,77.19],[5,4]),
 ([135,242],[37.07,-27.74,72.93],[7,7]),
 ([29,190],[13.93,-27.91,73.76],[7,6])]
ojo2=[64.1,-16.3,75.405,-.74,-.055,-.008,633.,0.]
guia4=[
 ([129,43],[37.0,-27.1,77.12],[6,6]),
 ([690,4],[45.7,-26.91,77.23],[10,9]),
 ([142,63],[37.08,-27.73,76.98],[8,5]),
 ([685,35],[45.7,-27.54,77.08],[6,5]),
 ([666,325],[45.70,-27.54,73.26],[8,16]),
 ([144,282],[37.08,-27.73,73.10],[9,9]),
 ([113,214],[28.12,-36.42,73.89],[16,14])]
ojo4=[45.4,-18.48,74.22,-1.23,.022,.054,620.,.0]
def estimar():
   y2,dp=ajustar(guia2,ojo2,ojo2,[3.,2.,.42,.19,.09,.033,82.,.074])
   y4,dq=ajustar(guia4,ojo4,ojo4,[2.,1.4,.33,.15,.06,.021,110.,.068])
   return y2,dp,y4,dq
guia6=[
 ([111,332],[12.17,-36.80,70.54],[9,6]),
 ([109,152],[12.01,-36.93,73.9],[8,6]),
 ([279,366],[11.302,-30.56,70.57],[9,7]),
 ([564,374],[13.77,-28.33,70.55],[9,7]),
 ([589,113],[13.86,-28.09,73.63],[8,10]),
 ([626,305],[14.28,-27.61,71.38],[12,7]),
 ([620,361],[14.18,-27.82,70.45],[12,8])]
ojo6=[6.1,-23.45,71.56,-2.36,.018,-.003,693.,.0]

def obtener():
   y2,dp,y4,dq=estimar()
   y6,dr=ajustar(guia6,ojo6,ojo6,[2.,1.4,.28,.15,.06,.021,108.,.072])
   return [(2,y2,dp,guia2),(4,y4,dq,guia4),(6,y6,dr,guia6)]
def memoria():
    from shapely import LineString,Point
    vistas.fuentes.update({
       'Par2':('DGC Edificios y Direcciones 40227, calle Alfonso VI 2','7ecc4c6441b09840809bedbe62d33557ff0672c0097573a9e0e6bf28863c77dc'),
       'Par4':('DGC Edificios y Direcciones 40227, calle Alfonso VI 4','3956501dee22f2b3bb8b0b4b16feba3f17f62983b3b92818304f57d2564573b3'),
       'Par6':('DGC Edificios y Direcciones 40227, calle Alfonso VI 6','16914bba32f59cc81bf0b634f0b73d8924b87632e4f4a1ccda18e579656317e9')})
    cam={}
    a=obtener()
    for i,y,d,g in a:
        n='Par'+str(i)
        cam[n]=resolver(y,n,g,d)
        print(n,cam[n]['rms_radial_px'])
    compartidas=[]
    for p,q in [([142,183],[183,153]),([151,184],[236,155]),([172,185],[358,155]),([202,186],[519,157])]:
        pt,dis=cruce(a[0][1],a[1][1],p,q)
        h=LineString(anillos(581)[2:6]).distance(Point(pt[:2]))
        compartidas.append(dict(px_dos=p,px_cuatro=q,cruce_uvz=pt.tolist(),entre_rayos=round(dis,4),al_muro=round(h,4)))
    px=np.linalg.norm(anillos(787)[4]-anillos(787)[5])
    return dict(camaras=cam,control_sin_ajustar=compartidas,
        situacion='Replanteo indicativo con puntos de los aleros, encuentros, apoyo del pretil y restitución. No prueba dimensiones de obra.',
        chaflan_seis={'longitud_arista_catastro':float(px),'criterio':'La arista del chaflán a nivel de cubierta no bastaría para el ancho aparente. Se conserva en cubierta y se ensaya un portón retranqueado bajo el alero. Posición de jambas inferida, pendiente de campo.'})
if __name__=='__main__':escribir(fuera/'Camaras.json',memoria())
