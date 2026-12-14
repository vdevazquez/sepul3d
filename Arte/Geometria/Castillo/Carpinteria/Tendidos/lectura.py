"""Contraste de la huella de cada tramo en las dos perspectivas renderizadas."""
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
from scipy.ndimage import map_coordinates
D=Path(__file__).resolve().parent
G=D.parents[2]
def leer(f):return json.loads(Path(f).read_text(encoding='utf-8'))
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
vistas=leer(D/'Calle.json')
geometria=leer(D/'Tendido.json')
opticas=leer(G/'Opticas.json')
assert vistas['ensayo']==geometria['sha256_glb']
resultado={'firmas':{f.name:sha(f)for f in [D/'Calle.json',D/'Tendido.json',G/'Opticas.json',Path(__file__)]},
           'criterio':'Comparación A menos B en luma sRGB, de 0 a 255. Se muestrea una vez por columna dentro del 90 % central de la longitud proyectada de cada tramo. Se busca la máxima reducción de luma en la banda central de ±1 px. El control repite la medición 5 px arriba y abajo. El porcentaje recoge muestras con una reducción superior a 8 unidades. Las imágenes se comparan sin estirar ni trasladar.',
           'camaras':{}}
for k,toma in vistas['tomas'].items():
    o=opticas[k]
    assert np.max(np.abs(np.array(o['xyz'])-toma['xyz']))<1e-5
    imgs=[]
    for letra,t in [('A','base'),('B','sha256')]:
        f=D/'Calle'/(k+'_'+letra+'.png')
        assert sha(f)==toma[t]
        with Image.open(f)as im:
            assert im.info['cycles.ViewLayer.samples']=='8'
            imgs.append(np.asarray(im.convert('RGB'),float)@np.array([.2126,.7152,.0722]))
    a,b=imgs
    h,w=a.shape
    assert a.shape==b.shape
    delta=a-b
    res={'tamano_px':[w,h],'tramos':{}}
    resultado['camaras'][k]=res
    for nombre in ('Trigo','Barbacana'):
        q=geometria['tramos'][nombre]
        xyz=np.array(q['xyz'])
        proj=np.c_[xyz,np.ones(len(xyz))]@np.array(o['ndc_filas']).T
        x,y=((proj[:,:2]/proj[:,3,None])*[.5,-.5]+.5).T*np.array([[w],[h]])-.5
        assert np.diff(x).min()>0
        ancho=np.array([min(x),max(x)])
        px0,px1=np.quantile(x,[.05,.95])
        xx=np.arange(max(0,int(np.ceil(px0))),min(w,int(px1)+1))
        yy=np.interp(xx,x,y)
        dentro=(yy>=6)&(yy<h-7)
        xx,yy=xx[dentro],yy[dentro]
        grosor=2*q['radio_m']*o['focal_px']*w/o['ancho_px']/proj[:,3]
        fila={'n':len(xx),'contactos_proyectados_px':np.c_[x,y][[0,-1]].round(3).tolist(),
            'diametro_aparente_min_max_px':[round(float(grosor.min()),3),round(float(grosor.max()),3)]}
        res['tramos'][nombre]=fila
        if not len(xx):continue
        def perfil(dy):return np.stack([map_coordinates(delta,(yy+dy+d,xx),order=1)for d in [-1,0,1]]).max(0)
        for tag,z in [('eje',perfil(0)),('control_5px',np.r_[perfil(-5),perfil(5)])]:
            fila[tag]={'P25_P50_P75':np.quantile(z,[.25,.5,.75]).round(3).tolist(),'oscurece_mas_de_8_pct':round(float(100*(z>8.).mean()),3)}
        print(k,nombre,fila)
(D/'Lectura.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
