"""Lee las salidas de prueba de Three.js en las líneas de visión del estudio.

Requiere prueba.json, los 18 JPEG del navegador y los ocho PNG de Calzadas.
Comprueba cámara, quaternion y proyección. La luz difiere entre motores.
"""
from pathlib import Path
import math,sys,hashlib,json,argparse
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation
D=Path(__file__).resolve().parent
G=D.parent
def leer(f):return json.loads(Path(f).read_text(encoding='utf-8'))
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def n(x):return np.asarray(x).round(5).tolist()
def mediana(x):return n(np.median(x,axis=0))
def imagen(f,ids,w,h):
    with Image.open(f)as im:
        assert im.size==(w,h)
        # Repetir los centros de pantalla con la misma abertura horizontal.
        a=np.floor(((ids%64)+.5)*w/64).astype(int)
        b=np.floor(h/2+((ids//64)+.5-18)*w/64).astype(int)
        o=int(round(2*w/936))
        rgb=np.asarray(im.convert('RGB'))
        luma=lambda q: q@np.array([.2126,.7152,.0722])
        y=luma(rgb[b,a])
        detalle=(np.abs(luma(rgb[b,a+o])-luma(rgb[b,a-o]))+np.abs(luma(rgb[b+o,a])-luma(rgb[b-o,a])))/2
        return dict(archivo=f.name,sha256=sha(f),centros=len(a),mediana_rgb=mediana(rgb[b,a]),
            luma=mediana(y),detalle=mediana(detalle),distancia_px=2*o),y
def paridad(f,t):
    # Blender E,N,H se lee en Three.js como E,H,-N.
    def conv(v):return [v[0],v[2],-v[1]]
    assert math.dist(conv(t['xyz']),f['camara'])<1.e-6
    g=Rotation.from_quat(f['quaternion'])
    assert math.dist(conv(t['frente']),g.apply([0.,0.,-1.]))<1.e-6
    assert math.dist(conv(t['arriba']),g.apply([0.,1.,0.]))<1.e-6
    assert abs(f['fov']-56)<.00001
def perc(x,y):return n(np.percentile(np.abs(x-y),[5,50,95]))
def ejecutar(origen,salida):
    web=leer(origen/'prueba.json')
    opticas=leer(G/'Opticas.json')
    celdas=leer(D/'Rayos.json')['vistas']
    r={'archivos':{'prueba.json':sha(origen/'prueba.json'),'Opticas.json':sha(G/'Opticas.json'),
        'Rayos.json':sha(D/'Rayos.json'),'cruce_web.py':sha(Path(__file__))},
        'magnitudes':'Una muestra por centro de celda con opacidad superior al 99,9 %. Luma de pantalla Rec. 709 en sRGB. Diferencia media entre sendos vecinos horizontales y verticales a +/- 2 píxeles en Blender y +/- 3 en Three.js. Las ternas son P05, mediana y P95. Luz, exposición, compresión JPEG y sombreado son distintos.',
        'series':{}}
    def registro(f,k,letra):
        nombre=origen/f['foto']
        paridad(f,opticas[k])
        assert sha(nombre)==f['sha'] and nombre.name==k+'_'+str(f['minuto'])+'_'+letra+'.jpg'
        return nombre
    print('Vista, minuto, muestras, luma Cycles A/B, luma Three A/B/L, detalle Cycles A/B, detalle Three A/B/L, |B-L| en Three')
    for f in web['series']['A']['imagenes']:
        k,m=f['toma'],f['minuto']
        assert web['camaras'][k]==opticas[k]
        ids=np.asarray([u[0]for u in celdas[k]if u[-1]>.999])
        nom=k+'_'+str(m)
        lecturas={};y={}
        for modo in 'AB':
            lecturas['c'+modo],y['c'+modo]=imagen(D/'Vistas'/(k+'_'+modo+'.png'),ids,936,526)
        for modo in 'ABL':
            extra,=[d for d in web['series'][modo]['imagenes']if d['toma']==k and d['minuto']==m]
            img=registro(extra,k,modo)
            lecturas['t'+modo],y['t'+modo]=imagen(img,ids,1440,810)
        t={'lecturas':lecturas,'delta':{a+'_'+b:perc(y[a],y[b])for a,b in [('tB','tL'),('tA','tB'),('cA','cB')]}}
        r['series'][nom]=t
        print(k,m,len(ids),*[round(lecturas[q][e],1) for e in ('luma','detalle')for q in ('cA','cB','tA','tB','tL')],t['delta']['tB_tL'],flush=True)
    assert len(r['series'])==6
    salida.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('origen',type=Path)
    args.add_argument('salida',type=Path)
    a=args.parse_args()
    ejecutar(a.origen,a.salida)
