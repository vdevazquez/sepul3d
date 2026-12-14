"""Intersección de las vistas nativas 1024 × 576 con triángulos de los edificios y del suelo."""
import ctypes,sys,subprocess,tempfile,json
from pathlib import Path
import numpy as np
B=Path(__file__).resolve().parent
R=B.parent
sys.path.insert(0,str(R))
from cribar import A
def escena():
    # Recuperar la vista de diagnóstico previa al montaje del cierre.
    A.control.pop('Cierre',None)
    with tempfile.TemporaryDirectory() as carpeta:
        dll=Path(carpeta)/'proyeccion.so'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(A.base/'proyeccion.cpp'),'-o',str(dll)],check=True)
        A.mundo=m=A.Escena(ctypes.CDLL(str(dll)))
        A.ver_banco()
    return m
def raster(m,nombre):
    datos=A.leer(R/'Vistas_estudio.json')
    k=next(e for r in datos['recorridos']for e in r['estaciones']if e['id']==nombre)
    x,y,z,yaw,pitch=k['pose'];width,height=1024,576
    codigos=m.k
    m.k=np.arange(len(codigos),dtype=np.int32)+1
    try: cara,inv,c,f=m.ver([x,y,z],yaw,pitch,width,height,datos['fovVertical'],48.)
    finally:m.k=codigos
    ids=codigos[cara-1].copy()
    ids[cara==0]=0
    ii,jj=np.indices((height,width));origin,der,arriba,frente=c
    u=(jj+.5-width/2)/f;v=(height/2-ii-.5)/f
    dir=frente[None,None,:]+u[:,:,None]*der+v[:,:,None]*arriba
    xyz=origin+dir/np.where(inv>0,inv,np.nan)[:,:,None]
    return ids,xyz,cara,m.t,k
def etiqueta(i):
    if i<4:return ['vacío','suelo','tapa','sin asignar'][i]
    return A.tramos[i%A.escala]['id']
def apoyo(v,col,desde=140,hasta=520):
    ids,xyz,cara,t,k=v
    yy=np.where(ids[desde:hasta,col]==1)[0]
    if not len(yy):return None
    y0=int(yy[0]+desde)
    return y0,etiqueta(ids[y0-1,col]),xyz[y0,col],xyz[y0-1,col],t[cara[y0,col]-1]
if __name__=='__main__':
    m=escena()
    for nombre in ['PV37','PI03']:
        info=raster(m,nombre);print(nombre)
        for col in (range(443,948,20)if nombre=='PV37'else range(8,380,28)):
            a=apoyo(info,col)
            if a:
                y0,tag,q,r,_=a;print(col,y0,tag,np.round(q,2),np.round(r,2))
        if '--guardar' in sys.argv or '--verificar' in sys.argv:
            ids,xyz,cara,malla,pose=info
            if nombre=='PV37':
                y0=np.where(ids!=1,np.arange(576)[:,None],0).max(axis=0)+1
                puntos=[dict(id=k,x=x,y=int(y0[x]),xyz=xyz[y0[x],x].round(5).tolist()) for k,x in zip('ABCD',[635,688,606,549])]
                if '--verificar' in sys.argv:
                    assert puntos==json.loads((B/'Puntos.json').read_text())
                else:(B/'Puntos.json').write_text(json.dumps(puntos,indent=2)+'\n')
            else:puntos=[dict(id='E',x=200,y=200,xyz=xyz[200,200].round(5).tolist())]
            for p in puntos:
                x,y=p['x'],p['y']
                p.update(frente=etiqueta(ids[y-1,x]),proyectado=etiqueta(ids[y,x]),xyz_previo=xyz[y-1,x].round(5).tolist(),triangulo=malla[cara[y,x]-1].round(5).tolist())
            total,muestras=A.muestreo(ids)
            por_frente={k:round(int(v)*100/ids.size,4)for k,v in total.items()if v>ids.size*.002}
            if '--verificar' in sys.argv:
                print(nombre,'contraste de rayos correcto')
                continue
            (B/(nombre+'.json')).write_text(json.dumps(dict(pose=pose['pose'],pk_m=pose['pk_m'],puntos=puntos,frentes_pct=por_frente),indent=2,ensure_ascii=False)+'\n')
        if '--cache' in sys.argv:
            d=Path(sys.argv[sys.argv.index('--cache')+1])
            np.savez(d/(nombre+'.npz'),ids=info[0],xyz=info[1],cara=info[2],t=info[3][info[2]-1])
