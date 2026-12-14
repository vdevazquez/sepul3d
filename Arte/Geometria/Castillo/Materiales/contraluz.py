"""Efecto de la perspectiva, la dirección solar y el muestreo en las dos torres."""
import os,sys,math,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation
sys.dont_write_bytecode=True
from observacion import D,G,leer,sha,n,guardar,agregar,serie
P=Path(os.environ.get('PERSPECTIVA',D/'Perspectiva'))
def pantalla(camara,pose,caja,sx,sy):
    # Proyección de los cuatro vértices del encuadre real en C100.
    # El ojo del peatón queda 11 mm por encima del centro estimado.
    x,y,z,a,b,r,f,dx,dy=pose
    u,v,U,V=caja
    corners=np.array([(u,v),(U,v),(U,V),(u,V)])
    rayo=np.c_[(corners[:,0]/sx-480-dx)/f,np.ones(4),
               (621+dy-corners[:,1]/sy)/f]
    direccion=Rotation.from_euler('ZYX',[a,r,b]).apply(rayo)
    assert camara['alto_px']==810 and camara['ancho_px']==1440
    M=np.array(camara['ndc_filas'])
    def xyz(d):
        world=direccion*d+[x,y,z]
        p=np.c_[world,np.ones(4)]@M.T
        return np.c_[480+480*p[:,0]/p[:,3],270-270*p[:,1]/p[:,3]]
    # La elección del plano apenas varía la lectura. Se acota en 25 a 45 m.
    centro=xyz(35.)
    delta=max(np.linalg.norm(xyz(d)-centro,axis=1).max()for d in [25.,45.])
    assert delta<.12 and (centro>0).all()and(centro<[960,540]).all()
    return centro,n(delta)
def leer_c100(im,esquinas):
    # Centros de píxel completamente interiores al cuadrilátero.
    x,y=np.floor(esquinas.min(0)).astype(int)
    X,Y=np.ceil(esquinas.max(0)).astype(int)
    v,u=np.mgrid[y:Y,x:X]
    p=np.stack([u+.5,v+.5],axis=2)
    a=esquinas
    d=np.roll(a,-1,axis=0)-a
    w=p[:,:,None,:]-a
    interior=(w[:,:,:,1]*d[:,0]-w[:,:,:,0]*d[:,1]>.5*np.linalg.norm(d,axis=1)).all(axis=2)
    rgb=im[v[interior],u[interior]]
    assert len(rgb)>45
    return dict(pixeles=len(rgb),rgb_mediana=n(np.median(rgb,axis=0)),
        luma_mediana=n(np.median(rgb@np.array([.2126,.7152,.0722]))))
def medir():
    vistas=leer(D/'Vistas.json')
    ref=leer(D/'Observacion.json')['fotos']['castillo']['paños']
    datos=leer(P/'Optica.json')
    for f,h in datos['sha256'].items():assert sha(D/f)==h
    sx,sy=datos['referencia']['escala']
    pose=datos['referencia']['pose']
    salida={'sha256':{'contraluz.py':sha(Path(__file__)),'Perspectiva/Optica.json':sha(P/'Optica.json'),'Medidas.json':sha(D/'Medidas.json')},
        'lectura':'Los tres rectángulos de 2025 se leen sin cambiar de posición en las nuevas proyecciones. Los planos perpendiculares de 100 píxeles por metro y la imagen de peatón C100 aportan dos controles de sensibilidad. Para C100 solo se lee la luma en la pequeña huella de cada ventana. Se escoge la mediana de las ventanas por torre.',
        'limites':'Cada comparación conserva materiales A o B y la misma energía de sol. La dirección alternativa de febrero es hipotética. Un mejor ajuste en un recorte puede ser efecto de luz, óptica, procesado de la foto o muestreo. No mide la reflectancia ni resuelve la hora de la fotografía.', 'grupos':{}}
    ortho=leer(D/'Medidas.json')['medianas']
    for grupo in ('torreon_central','torreon_derecho'):
        real=ref[grupo]
        ensayos={}
        for etapa in ('Octubre','Febrero'):
            for modo in ('A','B'):
                clave=etapa+'_'+modo
                nombre=grupo+'_'+clave
                t=datos['tomas'][nombre]
                archivo=P/(nombre+'.png')
                assert sha(archivo)==t['sha256']
                izq,arr,der,aba=t['caja_px']
                with Image.open(archivo)as pic:
                    assert pic.size==(der-izq,aba-arr)
                    raster=np.asarray(pic.convert('RGB')).astype(np.float64)
                recortes=[]
                for registro,ray in zip(real['muestras'],t['muestras'],strict=True):
                    assert ray['rectangulo_px']==registro['rectangulo_px']
                    a,b,c,d=registro['rectangulo_px']
                    assert izq<=a<c<=der and arr<=b<d<=aba
                    pixeles=raster[b-arr:d-arr,a-izq:c-izq]
                    recortes.append(serie(pixeles,np.array(registro['px_por_m'])))
                ensayos[clave]=dict(ventanas=recortes,mediana=agregar(recortes))
        peaton={}
        for modo in ('A','B'):
            foto=vistas['lotes'][modo]['vistas']['C100']
            archivo=D/'Vistas'/foto['captura']
            assert sha(archivo)==foto['sha256']and foto['tamano_px']==[960,540]
            with Image.open(archivo)as im:rgb=np.asarray(im.convert('RGB'))
            marcos=[]
            for w in real['muestras']:
                marco,delta=pantalla(vistas['opticas']['C100'],pose,w['rectangulo_px'],sx,sy)
                marcos.append(dict(cuatro_vertices=n(marco),diferencia_max_25_a_45m_px=delta,**leer_c100(rgb,marco)))
            peaton[modo]=dict(ventanas=marcos,mediana=agregar(marcos))
        tabla={}
        for k in ['luma_mediana','angulo_RG_GB_grados','contraste_3cm','contraste_8cm']:
            t={'foto':real['mediana'][k]}
            for modo in ('A','B'):
                t['Alzado_'+modo]=ortho[modo][grupo][k]
                for etapa in ('Octubre','Febrero'):
                    clave=etapa+'_'+modo
                    t[clave]=ensayos[clave]['mediana'][k]
                if k=='luma_mediana':t['C100_'+modo]=peaton[modo]['mediana'][k]
            tabla[k]=t
            print(grupo,k,t)
        salida['grupos'][grupo]=dict(tabla=tabla,escena=ensayos,peaton=peaton)
    guardar(P/'Medidas.json',salida)
if __name__=='__main__':medir()
