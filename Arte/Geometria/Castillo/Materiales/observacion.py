"""Mide fragmentos de pared en dos fotos. No guarda las muestras de imagen.
Las coordenadas se leen en los JPEG originales. Solo exporta agregados.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import sys,hashlib,json
D=Path(__file__).resolve().parent
G=D.parents[1]
sys.path.insert(0,str(D.parent/'Portal1'))
sys.dont_write_bytecode=True
from lectura import H,reproyectar,rect
def leer(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def n(x):return np.array(x).round(5).tolist()
def guardar(p,o):Path(p).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Rectángulos interiores a paños entre huecos. Sin vidrios, forja, escudo,
# moldura del vano, vegetación, tendido, borde abierto del cielo ni cornisa.
parches={
 'regidor':{
    'PB':[(833,1875,1021,2061),(1640,2074,1762,2308),(1702,2270,2048,2351),(247,1816,378,1969)],
    'P1':[(942,1342,1085,1490),(1501,1331,1663,1493),(398,1342,503,1481)],
    'P2':[(303,951,445,1178),(939,947,1157,1020),(1511,945,1701,1020)],
    'torreon_central':[(437,253,541,703),(666,129,823,727)],
    'torreon_derecho':[(1754,380,2028,759)]},
 'castillo':{
    'PB':[(1055,2105,1146,2200),(1492,2213,1558,2370),(1602,2325,1728,2391),(770,2154,877,2206)],
    'P1':[(1110,1748,1198,1838),(1438,1724,1535,1813),(832,1747,885,1833)],
    'P2':[(762,1501,833,1653),(1100,1473,1225,1506),(1418,1447,1536,1472)],
    'torreon_central':[(855,818,955,1289),(926,650,1023,842)],
    'torreon_derecho':[(1759,830,1920,1219)]}}
def plano(k,fotos,fuente):
    px=np.array(fuente['esquinas_'+k+'_px'])*np.array(fotos[k]['original_px'])/fotos[k]['miniatura_px']
    return H(px,np.array([[0,0],[9.938,0],[9.938,8.949],[0,8.949]]))
def escala(h,xy):
    p=reproyectar(h,rect(xy))
    e=np.r_[np.linalg.norm(p[1]-p[0]),np.linalg.norm(p[3]-p[0])]
    return np.subtract(xy[2:],xy[:2])/e
def serie(rgb,escala):
    # Luma aproximada sRGB, no luminancia en unidades fotométricas.
    # Gaussianas iguales a escala del paño para separar la variación por pieza
    # de la de la junta. El fondo de 8 cm no mide el contraste de la fachada.
    y=rgb@np.array([.2126,.7152,.0722])
    senal=gaussian_filter(y,.008*escala[::-1],mode='reflect')
    def contraste(s):
        fondo=gaussian_filter(senal,s*escala[::-1],mode='reflect')
        d=(senal-fondo)/np.maximum(fondo,32.)
        q=np.percentile(d,[2,98])
        return np.sqrt(np.mean(np.clip(d,*q)**2))
    def ritmo(eje):
        ds=max(1,int(round(escala[eje]*.055)))
        a=senal if eje==0 else senal.T
        assert ds<a.shape[1]/2
        k=a[:,ds:]-a[:,:-ds]
        return np.mean(np.abs(k))/np.mean(senal)
    u=ritmo(0);v=ritmo(1)
    color=np.median(rgb.reshape(-1,3),0)
    xm=np.median(senal)
    def indice(a,b):return float((a-b)/xm)
    rg,gb=indice(*color[:2]),indice(*color[1:])
    ang=np.degrees(np.arctan2(gb,rg))
    c3,c8=contraste(.03),contraste(.08)
    return dict(rgb_mediana=n(color),luma_mediana=n(xm),percentiles_luma=n(np.percentile(senal,[10,90])),
        desviacion_RG=n(rg),desviacion_GB=n(gb),croma_relativo=n(np.hypot(rg,gb)),angulo_RG_GB_grados=n(ang),
        contraste_3cm=n(c3),contraste_8cm=n(c8),diferencia_x_55mm=n(u),diferencia_y_55mm=n(v),
        razon_y_x=n(v/max(.00001,u)))
def agregar(serie):
    return {k:n(np.median([s[k]for s in serie],axis=0))for k in serie[0]}
def medir(paths):
    base=D.parent/'Portal1/Lectura.json'
    control=G.parent/'Referencias/Contraste_F01.json'
    f=leer(base)['fotos']
    datos={'credito':'Jl FilpoC, 18/02/2025, CC BY-SA 4.0. Referencias y huellas SHA-256 en las lecturas del portal. Medidas numéricas y anotaciones propias.',
           'metodo':'Regiones entre vanos escogidas en ambos originales sin objetos añadidos. Luma relativa calculada en sRGB. Se aplican filtros de anchura 8, 30 y 80 mm y se mide el contraste local entre escalas frente al propio fondo, limitado entre percentiles 2 y 98. En X e Y, diferencia media a 55 mm sobre luma media. Cromaticidad relativa por diferencia de las medianas de canal dividida por la mediana de luma. El ángulo se refiere al vector (R−G, G−B). Todas las agrupaciones usan medianas por recorte.',
           'limites':'La escala en 0540 procede de una homografía de fachada. En las torres se estima una escala aparente por anchura del tambor y diámetro de huella, sin corregir la proyección sobre el cilindro. El ángulo de luz, el cielo, la exposición, el revelado, el enfoque y la compresión son inciertos. Las diferencias no calibran albedo ni rugosidad.',
           'sha256':{k.relative_to(G.parent).as_posix():sha(k)for k in [base,control,Path(__file__)]},
           'fotos':{}}
    grupos={}
    for k,jpeg in zip(parches,map(Path,paths),strict=True):
        sig=sha(jpeg)
        assert f[k]['original_sha256']==sig
        with Image.open(jpeg)as im:
            assert list(im.size)==f[k]['original_px']
            h=plano(k,f,leer(control)['plano_0540'])
            muestra=np.asarray(im)
            foto={'url':f[k]['origen'],'sha256':sig,'paños':{}}
            for grupo,recortes in parches[k].items():
                q=[]
                for xy in recortes:
                    if grupo.startswith('torreon'):
                        # Ancho aparente en los originales según la silueta y el replanteo DGC.
                        tam={'regidor':(752,599),'castillo':(502,433)}[k]
                        es=np.repeat((tam[0]/5.584 if grupo.endswith('central')else tam[1]/5.532),2)
                    else:es=escala(h,xy)
                    a,b,c,d=xy
                    rgb=muestra[b:d,a:c].astype(float)
                    metrica=serie(rgb,es)
                    q.append(dict(rectangulo_px=list(xy),px_por_m=n(es),medidas=metrica))
                    grupos.setdefault(grupo,[]).append(metrica)
                foto['paños'][grupo]=dict(mediana=agregar([p['medidas']for p in q]),muestras=q)
            datos['fotos'][k]=foto
    datos['medianas']={g:agregar(t) for g,t in grupos.items()}
    return datos
if __name__=='__main__':
    d=medir(sys.argv[1:])
    guardar(D/'Observacion.json',d)
    for k,t in d['medianas'].items():print(k,t['rgb_mediana'],t['angulo_RG_GB_grados'],t['contraste_3cm'],t['contraste_8cm'],t['razon_y_x'])
