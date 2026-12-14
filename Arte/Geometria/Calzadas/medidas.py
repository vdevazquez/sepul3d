"""Contrasta en planta los rayos del montaje y mide el par sobre la misma máscara.

La luminancia aparente de pantalla se calcula en sRGB sobre muestras opacas.
No se estima color de la piedra a partir del render.
"""
from pathlib import Path
import math,sys,hashlib,json
import numpy as np
from PIL import Image

D=Path(__file__).resolve().parent
G=D.parent
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
from banda_calzada import planta

def sha(f):
    with open(f,'rb')as a:return hashlib.file_digest(a,'sha256').hexdigest()
def leer(f):return json.loads(Path(f).read_text(encoding='utf-8'))
def r(a):return np.asarray(a).round(7).tolist()
def percentiles(a):return r(np.percentile(a,[5,50,95],axis=0))
def texto(s):
    try:return s.encode('latin1').decode('utf-8')
    except UnicodeError:return s
def toma(k,modo,ficha,fila,col):
    archivo=D/'Vistas'/(k+'_'+modo+'.png')
    with Image.open(archivo)as pic:
        assert pic.size==(936,526)
        assert texto(pic.info['Camera'])==ficha['nombre']
        assert texto(pic.info['Scene']).startswith('03 ·')
        assert pic.info['cycles.ViewLayer.samples']=='8'
        w,h=pic.size
        xy=np.c_[(col+.5)*w/64,h/2+((fila+.5)-18)*w/64]
        a,b=np.floor(xy).astype(int).T
        assert min(a.min(),b.min())>1 and a.max()<w-2 and b.max()<h-2
        pix=np.asarray(pic.convert('RGB')).astype('float64')
        y=pix@np.asarray([.2126,.7152,.0722])
        l=y[b,a]
        # Contraste de pantalla en las dos direcciones. El par comparte la
        # misma máscara opaca y los mismos centros de muestreo.
        kx=np.abs(y[b,a+2]-y[b,a-2])
        ky=np.abs(y[b+2,a]-y[b-2,a])
        foto=dict(captura=archivo.name,sha256=sha(archivo),tamano_px=list(pic.size),
            motor='Cycles',muestras=int(pic.info['cycles.ViewLayer.samples']),
            rgb_mediana=r(np.median(pix[b,a],axis=0)),luma=percentiles(l),
            diferencias_a_4px=percentiles((kx+ky)/2))
    return foto,l
def medir():
    archivos=['Calzadas/'+f for f in ['Base.sha256','vistas.py','medidas.py','Rayos.json','Control_T02.json','Control_BA01.json']]
    archivos+=['control_miradas_calzada.json','Opticas.json','Miradas_calzada.json','firmes.json','banda_calzada.py',
        '../Calzada/BA01.json','../Calzada/Adoquin/Hiladas.json','../Referencias/Pavimentos/Texturas.json']
    sha256={k:sha(G/k)for k in archivos}
    opticas=leer(G/'Opticas.json')
    rayos=leer(D/'Rayos.json')
    informe=leer(G/'control_miradas_calzada.json')
    montaje=leer(G/'control_montaje.json')
    for f,h in informe['sha256'].items():assert sha(G/f)==h
    assert rayos['tamano']==[64,36]
    visor=dict(sha256=sha256,base={f:h for h,f in (s.split()for s in (D/'Base.sha256').read_text(encoding='utf-8').splitlines())},
        muestra='La luma aparente usa 0,2126 R + 0,7152 G + 0,0722 B en el PNG sRGB. Se selecciona un píxel por rayo con alfa > 0,999. Las ternas son P05, mediana y P95. El detalle mide la media de las diferencias absolutas entre vecinos a dos píxeles a cada lado, en ambos ejes. Incluye la iluminación y el ruido del render.',
        alcance='Los dos lados comparten la escena 03 de PLANO 10. Solo se cambian el material y las UV de la lámina estudiada. El control de rayos corresponde al montaje posterior, con las posiciones y mallas verificadas.',
        vistas={})
    controles={z:leer(D/('Control_'+z+'.json'))for z in ('T02','BA01')}
    assert controles['T02']['mallas']==controles['BA01']['mallas']
    for z,ctrl in controles.items():
        assert ctrl['base']==ctrl['escena']==visor['base']['Estudio_Sepulveda.blend']
        assert ctrl['control']==montaje[z]
        assert not ctrl['imagenes']
    banda=leer(G.parent/'Calzada/Adoquin/Hiladas.json')
    t02=leer(G.parent/'Referencias/Pavimentos/Texturas.json')
    for k,celdas in rayos['vistas'].items():
        v=informe['vistas'][k]
        o=opticas[k]
        zona='T02'if k=='C110'else'BA01'
        cam=controles[zona]['camaras'][k]
        assert math.dist(cam['xyz'],o['xyz'])<.00001
        assert math.dist(cam['frente'],o['frente'])<.000001
        assert abs(cam['focal']-o['focal_mm'])<.000001 and abs(o['altura_m']-1.65)<.00001
        val=np.asarray(celdas)
        assert val.shape==(v['primer_impacto'],7)
        indices=val[:,0].astype(int)
        assert len(set(indices))==len(indices) and 0<=indices.min()<=indices.max()<2304
        fila,col=indices//64,indices%64
        xyz,uv,a=val[:,1:4],val[:,4:6],val[:,6]
        assert a.min()>-.001 and a.max()<1.001
        assert abs(a.sum()/2304-v['fraccion_ponderada_alfa'])<.000001
        ndc=np.c_[xyz,np.ones(len(xyz))]@np.asarray(o['ndc_filas']).T
        assert (ndc[:,3]>0).all()
        d=ndc[:,:2]/ndc[:,3:]
        esperado=np.c_[(col+.5)/32-1,1-(fila+.5)/18]
        reproy=np.linalg.norm((d-esperado)*[720.,405.],axis=1)
        assert reproy.max()<.03,reproy.max()
        if zona=='BA01':
            sd=uv*banda['periodo']-banda['origen_uv']
            nuevo=planta(banda['eje'],sd)
        else:
            matriz=np.vstack([t02['uv_blender_desde_abajo'],[0.,0.,1.]])
            nuevo=(np.c_[uv,np.ones(len(uv))]@np.linalg.inv(matriz).T)[:,:2]
        error_m=np.linalg.norm(nuevo-xyz[:,:2],axis=1)
        assert error_m.max()<(.008 if zona=='BA01'else .00001),error_m.max()
        validos=a>.999
        assert validos.sum()>180
        A,l=toma(k,'A',o,fila[validos],col[validos])
        B,m=toma(k,'B',o,fila[validos],col[validos])
        assert A['sha256']!=B['sha256']
        visor['vistas'][k]=dict(zona=zona,titulo=o['nombre'],A=A,B=B,
            celdas=len(indices),opacas=int(validos.sum()),error_reproyeccion_max_px=r(reproy.max()),
            error_interpolacion_m=percentiles(error_m),error_interpolacion_max_m=r(error_m.max()),
            delta_luma=percentiles(m-l),delta_absoluta=percentiles(np.abs(m-l)))
        print(k,len(indices),validos.sum(),r(reproy.max()),r(error_m.max()),A['luma'][1],B['luma'][1])
    (D/'Vistas.json').write_text(json.dumps(visor,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':medir()
