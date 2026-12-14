"""Entradas públicas acotadas para la comprobación de la Subida. No descarga nada.
python datos_subida.py TESELA.laz CARPETA_PNOA_2014_2017_2020
El caché en la misma carpeta permite repetir el estudio sin los originales.
"""
from pathlib import Path
import numpy as np
import sys, hashlib, json, gzip

R = Path(__file__).resolve().parent
P = R.parent
ROOT = P.parents[1]
def leer(f):
    return json.loads(Path(f).read_text('utf8'))
def guardar(nombre, valor):
    (R/nombre).write_text(json.dumps(valor, ensure_ascii=False, indent=1,
        default=lambda n: n.tolist() if isinstance(n,np.ndarray) else n.item(),
        allow_nan=False)+'\n','utf8')
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

EJES = leer(ROOT/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')
EJE = np.array(next(i[2] for i in EJES if int(i[-1])==292662915)[::-1])
B = np.diff(EJE,axis=0)
L = np.linalg.norm(B,axis=1)
S = np.r_[0,np.cumsum(L)]
T = B/L[:,None]
N = np.column_stack([-T[:,1],T[:,0]])

def situar(q):
    """Estación sobre el segmento más cercano, signo positivo a la izquierda al subir."""
    delta = q[:,None,:]-EJE[None,:-1,:]
    a = np.einsum('ijk,jk->ij',delta,T)
    b = np.einsum('ijk,jk->ij',delta,N)
    p = a.clip(0,L)
    d = np.hypot(p-a,b)
    i = np.arange(len(q)), d.argmin(axis=1)
    return np.c_[p[i]+S[i[1]], b[i], i[1], d[i]]

def recta(q):
    return np.column_stack([(q-EJE[-1])@T[-1]+S[-1], (q-EJE[-1])@N[-1]])

def mundo(s, e):
    return EJE[-1]+np.asarray(s-S[-1])[...,None]*T[-1]+np.asarray(e)[...,None]*N[-1]

def eje(s):
    return np.array([np.interp(s,S,x) for x in EJE.T]).T

def marco(sa,sb):
    u = eje(sb)-eje(sa)
    u /= np.linalg.norm(u)
    return eje((sa+sb)/2), u, np.array([-u[1],u[0]])

def local(q, sa, sb):
    o,u,n = marco(sa,sb)
    return np.column_stack([(q-o)@u+(sa+sb)/2,(q-o)@n])

def globales(s,e,sa,sb):
    o,u,n = marco(sa,sb)
    return o+np.asarray(s-(sa+sb)/2)[...,None]*u+np.asarray(e)[...,None]*n

def escribir(nombre,v,formato,cabecera):
    with (R/nombre).open('wb') as f:
        with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0) as g:
            np.savetxt(g,v,fmt=formato,delimiter=';',header=cabecera,encoding='utf8',comments='# ')

def suelo():
    return np.loadtxt(R/'Suelo.csv.gz',delimiter=';')

def claridad():
    indices = np.loadtxt(R/'Claridad.csv.gz',delimiter=';')
    for epoca in leer(R/'Procedencia.json')['ortos']:
        año = epoca['año']
        i,j,l = indices[indices[:,0]==año,1:].T
        x,y,h = epoca['esquina_y_paso_m']
        yield año, np.c_[x+(j+.5)*h,y-(i+.5)*h], l/3

def extraer_suelo(src):
    import laspy
    assert sha(src)==leer(P/'contraste_0530.json')['lidar']['sha256']
    out=[]
    with laspy.open(src) as f:
        for v in f.chunk_iterator(600000):
            x=np.asarray(v.x)-437250
            y=np.asarray(v.y)-4572050
            z=np.asarray(v.z)-900
            use=(x> -68)&(x<28)&(y>-5)&(y<48)&(z>77)&(z<116)
            use &= (np.asarray(v.classification)==2)&(np.asarray(v.withheld)==0)
            q=v[use]
            w=np.column_stack([x[use],y[use],z[use],q.intensity,q.return_number,
                               q.number_of_returns,q.point_source_id])
            out.append(w[situar(w[:,:2])[:,-1]<=4.8])
    todos=np.vstack(out).round(6)
    escribir('Suelo.csv.gz',todos,['%.3f']*3+['%d']*4,
             'X_m;Y_m;Z_m;intensidad;retorno;total;pasada')
    assert np.allclose(todos,suelo(),rtol=0,atol=.000001)
    return dict(fichero='PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz',
                fecha='2025-09-13',sha256=sha(src),clase=2,n=len(todos),
                descripcion='Corredor de 4,80 m a cada lado. Se excluyen retornos withheld.',
                producto='Suelo.csv.gz',producto_sha256=sha(R/'Suelo.csv.gz'),
                fuente='https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12911462',
                credito='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.')

def extraer_claridad(folder):
    from PIL import Image
    out=[]
    origen=[]
    for year in [2014,2017,2020,2023,2025]:
        if year<=2020:
            src=Path(folder)/f'map_PNOA{year}.png'
            x,y,h=-80,60,.2
            url=('https://www.ign.es/wms/pnoa-historico?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=PNOA'
                 +str(year)+'&STYLES=&CRS=EPSG:25830&BBOX=437170,4572040,437290,4572110&WIDTH=600&HEIGHT=350&FORMAT=image/png&TRANSPARENT=TRUE')
        else:
            src=P.parent/'Referencias/IGN/PNOA_2023_07_25cm.jpg' if year==2023 else P/'PNOA_expedita_2025.jpg'
            url='../../Referencias/IGN/salvador.json' if year==2023 else leer(P/'PNOA_expedita_2025.json')['url']
            h,_,_,dy,xc,yc=np.loadtxt(src.with_suffix('.jgw'))
            x=xc-437250-h/2
            y=yc-4572050+h/2
            assert dy==-h
        rgb=np.asarray(Image.open(src))
        ny,nx=rgb.shape[:2]
        assert (ny,nx)==((350,600) if year<=2020 else (1800,1800))
        i,j=np.where(np.ones((ny,nx),bool))
        k=(x+j*h> -70)&(x+j*h<30)&(y-i*h> -6)&(y-i*h<50)
        i,j=i[k],j[k]
        area=np.c_[x+(j+.5)*h,y-(i+.5)*h]
        keep=situar(area)[:,-1]<=4.8
        i,j=i[keep],j[keep]
        if rgb.shape[-1]==4:
            assert np.all(rgb[i,j,3]==255)
        out.append(np.c_[np.full(len(i),year),i,j,rgb[i,j,:3].sum(axis=1)])
        origen.append(dict(año=year,entrada=src.name,fuente=url,sha256=sha(src),n=len(i),
                        esquina_y_paso_m=[x,y,h]))
    escribir('Claridad.csv.gz',np.vstack(out),'%d','año;fila;columna;suma_RGB')
    return origen

if __name__=='__main__':
    nube=extraer_suelo(Path(sys.argv[1]))
    ortos=extraer_claridad(sys.argv[2])
    guardar('Procedencia.json',dict(consulta='2026-12-14',crs='EPSG:25830',origen_local=[437250,4572050,900],
        suelo=nube,ortos=ortos,licencia='https://creativecommons.org/licenses/by/4.0/',
        producto_orto='Claridad.csv.gz',producto_orto_sha256=sha(R/'Claridad.csv.gz'),
        credito_orto='Obra derivada de PNOA histórico, PNOA MA 2023 y PNOA LiDAR ortoimagen expedita 2025, CC BY 4.0 scne.es. IGN y Sistema Cartográfico Nacional de España. Muestreo de luminosidad de los centros de píxel, sin reproyección.',
        eje='© colaboradores de OpenStreetMap · ODbL 1.0 · https://www.openstreetmap.org/way/292662915',
        codigo_calle='Se usa en sentido ascendente para seleccionar una zona. La geometría del eje se conserva en su base propia.'))
    print('Retornos y centros de píxel',nube['n'],[(i,len(p))for i,p,v in claridad()])
