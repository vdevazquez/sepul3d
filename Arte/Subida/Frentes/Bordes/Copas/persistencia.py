"""Contraste de color en cinco coberturas públicas, sin proyectar imágenes en el motor."""
from pathlib import Path
import numpy as np
from PIL import Image
import sys,hashlib
from estratos import B,R,M,Nube,oculta,save
from shapely import contains_xy
from shapely.geometry import Polygon
from shapely.ops import unary_union
from scipy.spatial import cKDTree
def historica(y,d):
    nombre='map_PNOA'+str(y)+'.png'
    url='https://www.ign.es/wms/pnoa-historico?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=PNOA'+str(y)+'&STYLES=&CRS=EPSG:25830&BBOX=437170,4572040,437290,4572110&WIDTH=600&HEIGHT=350&FORMAT=image/png&TRANSPARENT=TRUE'
    return cargar(d/nombre,[-80.,60.],5.,y,url)
def cargar(p,o,s,y,url=None):
    v=np.array(Image.open(p).convert('RGB')).astype(float)
    assert v.shape==((350,600,3)if s==5 else (1800,1800,3))
    return dict(capa=y,titulo=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),url=url,xy_superior_izquierdo=o,pixeles_por_m=s,valores=v)
def medida(d,xy):
    def color(dx,dy):
        x,y=np.floor((xy+np.array([dx,dy])-d['xy_superior_izquierdo'])*[1.,-1.]*d['pixeles_por_m']).astype(int).T
        r,g,b=d['valores'][y,x].T
        return (g-r)/(g+r+.01),g,r,b
    def pct(c):return round(float(np.mean(c))*100,2)
    a,g,r,b=color(0,0)
    incert=[pct(color(dx,dy)[0]>0)for dx in [-.5,0,.5]for dy in [-.5,0,.5]]
    return dict(n=len(a),gr_positivo_pct=pct(a>0),gr_superior_0025_pct=pct(a>.025),mediana_gr=round(float(np.median(a)),4),
                mediana_rgb=np.median([r,g,b],axis=1).round(2),rango_desplazamientos_medio_metro=[min(incert),max(incert)])
def analizar(w,raiz):
    ortos=[historica(y,raiz)for y in [2014,2017,2020]]
    ortos.append(cargar(B.parents[2]/'Referencias/IGN/PNOA_2023_07_25cm.jpg',[-225.,225.],4.,2023))
    ortos.append(cargar(B.parents[1]/'PNOA_expedita_2025.jpg',[-225.,225.],4.,2025))
    v=oculta(w)
    calle=(w.s>=2.4)&(w.s<24.85)&(w.e>1.3)&(w.e<=3.35)&(w.c==2)&(w.r==1)
    f=np.array([2.4,5.25,10.05,12.74,16.75,24.85])
    rangos=np.searchsorted(f[1:],w.s[v])
    _,alt=np.meshgrid(np.arange(-35.,-15.,.125),np.arange(21.,29.,.125))
    celdas=np.stack(np.meshgrid(np.arange(-35.,-15.,.125),np.arange(21.,29.,.125)),axis=-1).reshape(-1,2)
    z=M.suelo(celdas)
    condicion=np.ones(len(celdas),bool)
    casas=unary_union([Polygon(M.huella(i))for i in [506,507]])
    condicion&=~contains_xy(casas,*celdas.T)
    dista,j=cKDTree(w.xy[v]).query(celdas)
    condicion&=dista<=.42
    altura=w.z[v][j]-z
    bandas=np.array([0,2.4,3.8,12])
    res=[]
    for o in ortos:
        registro=dict(**{k:d for k,d in o.items()if k!='valores'},vegetal=medida(o,w.xy[v]),calle=medida(o,w.xy[calle]),
                      sectores=[medida(o,w.xy[v][rangos==i])for i in range(len(f)-1)],
                      plano_uniforme=medida(o,celdas[condicion]),
                      bandas_altura=[medida(o,celdas[condicion&(altura>=a)&(altura<b)])for a,b in zip(bandas,bandas[1:])])
        res.append(registro)
        print(o['capa'],registro['vegetal']['gr_positivo_pct'],registro['calle']['gr_positivo_pct'],
              [p['gr_positivo_pct']for p in registro['sectores']],registro['plano_uniforme']['gr_positivo_pct'],
              [p['gr_positivo_pct']for p in registro['bandas_altura']])
    return dict(credito='Obra derivada de PNOA histórico, PNOA MA julio de 2023, ortoimagen expedita de 2025 y LiDAR-PNOA-cob3 2022–2025. CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, producto derivado sin carácter oficial.',
             fecha_consulta='2026-12-13 y 14',referencia='EPSG 25830. E − 437250, N − 4572050 y cota − 900 en metros.',
             metodo='Calcular (G−R) entre (G+R+0,01) en los píxeles de los 296 primeros retornos vegetales de 2025 y los 269 de control de calle. Las coordenadas se reutilizan en las capas históricas. Para reducir el peso de píxeles repetidos, el ensayo de plano uniforme recorre una cuadrícula de 12,5 cm a menos de 42 cm de estas coordenadas, fuera de las huellas 0506 y 0507. Se agrupa por la altura del primer retorno más próximo menos la cota interpolada del terreno.',
             limites='No se igualan estaciones, radiometría, orientación del vuelo ni paralaje entre pasadas. El color queda afectado por sombra, exposición, crecimiento, desplazamientos y cubierta de fondo. Las capas históricas se identifican por nombre de año. Ningún valor permite identificar ejemplares ni especie.',
             sectores_m=f,bandas_altura_m=bandas,ortos=res)
if __name__=='__main__':
    d=analizar(Nube(sys.argv[1]),Path(sys.argv[2]))
    if '--guardar'in sys.argv:save('Persistencia.json',d)
