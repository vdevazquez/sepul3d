"""Contraste de color, filtrado espacial y soporte de las hojas. No se utilizan fotografías de fachadas."""
from pathlib import Path
import numpy as np
from PIL import Image
from shapely import contains_xy
from shapely.geometry import Polygon
from scipy.spatial import cKDTree
import sys,json,hashlib
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
from contraste import Nube,resumen,norma,M,leer,B
def save(p,v):(R/p).write_text(json.dumps(v,ensure_ascii=False,indent=1,default=lambda t:t.tolist())+'\n')
def base(f):
    v=np.asarray(Image.open(f),float);assert v.shape==(1800,1800,3)
    return dict(contenido=v,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),nombre=f.name)
def cromaticidad(orto,xy,offset=(0.,0.)):
    x,y=(xy+np.array(offset)).T
    rgb=orto['contenido'][(900-4*y).astype(int),(900+4*x).astype(int)]
    r,g,b=rgb.T
    return (g-r)/(g+r+.01)
def color(orto,xy):
    c=cromaticidad(orto,xy);proporcion=lambda a:round(float(np.mean(a)*100),2)
    sensibilidad=[proporcion(cromaticidad(orto,xy,(x,y))>0)for x in [-.5,0,.5] for y in [-.5,0,.5]]
    return dict(verde_supera_rojo_pct=proporcion(c>0),verde_supera_rojo_en_mas_de_025_pct=proporcion(c>.025),mediana=round(np.median(c),4),intervalo_desplazamientos_50cm=[min(sensibilidad),max(sensibilidad)])
def oculta(w,orden=True):
    return (w.s>=2.4)&(w.s<24.85)&(w.e>-2.4)&(w.e<1.6)&((w.r==1) if orden else True)&(w.c>=4)&(w.c<=5)
def analizar(w,guardar=False):
    a=base(B.parents[2]/'Referencias/IGN/PNOA_2023_07_25cm.jpg')
    b=base(B.parents[1]/'PNOA_expedita_2025.jpg')
    s,e=w.s,w.e;x,y,z=w.x,w.y,w.z;r=w.r
    cp=leer('Recinto.json')
    pol=Polygon(cp['bolsa_segregada'])
    traza=Polygon(cp['cierre_bruto'])
    libre=contains_xy(pol.buffer(-.06),x,y)
    linea=(s>=2.4)&(s<24.85)&(e>1.3)&(e<=3.35)&(w.c==2)&(r==1)
    ctx=oculta(w)
    def ficha(k):
        return dict(**w.clase(k),color2023=color(a,w.xy[k]),color2025=color(b,w.xy[k]))
    parciales=[]
    limites=[2.4,5.25,10.05,12.74,16.75,24.85]
    for j,(u,v)in enumerate(zip(limites,limites[1:])):
        q=ctx&(s>=u)&(s<v)
        parciales.append(dict(tramo=[u,v],**ficha(q)))
    # Análisis desde la calle. El vuelo oblicuo de la copa puede rebasar el muro.
    total=oculta(w,False)
    k=total.copy();pisos=np.zeros(len(k));pisos[k]=M.suelo(w.xy[k]);h=z-pisos
    # Retirar retornos bajos en el encuentro mineral y posibles mezclas de superficies.
    k&=np.where(libre,h>.64,h>2.42)
    # Mantener alejado el follaje del testero oeste entendido como un posible resalte mineral.
    k&=(x> -35.05)&(y>21.12)
    # La pared posterior coincide con el volumen 0506 y 0507. No atravesarlo.
    for j in [506,507]:
        k&=~contains_xy(Polygon(M.huella(j)).buffer(.15),x,y)
    # Retirar puntos espacialmente aislados y procurar no incluir los bordes de coronación.
    f=w.v[k,:3];dist=cKDTree(f).query(f,k=3)[0][:,2];k[np.flatnonzero(k)[dist>1.21]]=False
    ids=np.flatnonzero(k)
    # Agregar en celdas de 60 cm, conservando el retorno real más cercano al centro de cada celda ocupada.
    celdas=np.floor(w.v[ids,:3]/.6).astype(int);claves,inversa=np.unique(celdas,axis=0,return_inverse=True)
    plantas=[];soporte=[]
    for j,clave in enumerate(claves):
        grupo=ids[inversa==j]
        info=w.v[grupo,:3]
        izq=int(np.argmin(norma(info-np.mean(info,axis=0))))
        i=grupo[izq]
        dx=min(.61,.385+.065*(len(grupo)-1))
        # La altura se limita al máximo de los retornos de la celda para evitar un abombamiento general.
        mas_alto=max(z[grupo]);intr=bool(libre[i]);minimo=max(pisos[i]+(.43 if intr else 2.14),z[i]-.99)
        maximo=mas_alto
        if maximo-minimo<.24:continue
        sq=int(np.searchsorted(limites[1:],s[i]));actor=round(float(minimo),4)
        plantas.append([round(x[i],4),round(y[i],4),round(z[i],4),round(dx,4),actor,round(maximo,4),sq,len(grupo)])
        soporte.append(int(i))
    soporte=np.array(soporte)
    err=cKDTree(w.v[soporte,:3]).query(w.v[ids,:3])[0]
    meta=dict(fecha='2026-12-14',origen_local=[437250,4572050,900],EPSG=25830,
              ortos=[{k:v for k,v in m.items()if k!='contenido'}for m in [a,b]],
              cobertura=ficha(ctx),calle=ficha(linea),tramos=parciales,ecos_brutos=w.clase(total),ecos_filtrados=w.clase(k),retenidos=w.clase(np.isin(np.arange(len(x)),soporte)),
              distancia_muestra_celda=resumen(err),pixeles_distintos_25cm=len(np.unique(np.floor(w.xy[ctx]*4),axis=0)),
              criterio='Dividir (verde menos rojo) por la suma de ambos. Mostrar la fracción de ecos cuyo píxel resulta positivo y superior a 0,025. El color no prueba presencia, ubicación de troncos ni especie. Los píxeles pueden repetirse.',
              credito='Obra derivada de LiDAR-PNOA-cob3 2022–2025 y ortoimágenes PNOA MA julio de 2023 y PNOA expedita 2025, CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro 40227, producto derivado sin carácter oficial.')
    if guardar:
        save('Lectura.json',meta)
        save('Ramaje.json',dict(campos=['x','y','z','radio','inferior','superior','grupo','ecos'],copas=plantas,credito=meta['credito']))
    return meta
if __name__=='__main__':
    d=analizar(Nube(sys.argv[1]),'--guardar'in sys.argv)
    for k in ['cobertura','calle','ecos_brutos','ecos_filtrados','retenidos']:
        print(k,d[k]['n'],d[k]['multiples'],d[k].get('color2023',{}).get('verde_supera_rojo_pct'),d[k].get('color2025',{}).get('verde_supera_rojo_pct'))
    print(d['distancia_muestra_celda'])
