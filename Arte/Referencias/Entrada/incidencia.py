"""Primera superficie por píxel en dos estados. Solo sobre una copia de la escena 03."""
import sys,json,math,hashlib,subprocess,tempfile,ctypes
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
import numpy as np
from vistas import *
from collections import Counter
def grupo(lista,caso):
    tri=[];indices=[]
    for o in lista:
        z=o.data
        v=np.empty(len(z.vertices)*3,np.float32)
        z.vertices.foreach_get('co',v)
        a=np.empty(3*len(z.loop_triangles),np.int32)
        z.loop_triangles.foreach_get('vertices',a)
        m=np.array(o.matrix_world,dtype=np.float64)
        vv=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
        t=vv[a.reshape(-1,3)]
        if not len(t):continue
        if caso=='previo':
            ii=np.full(len(t),int(o['clave'][6:]),dtype=np.int32)
            ii[np.ptp(t[:,:,2],axis=1)<.001]+=10000
        elif caso=='nuevo':
            x=t[:,:,0].mean(axis=1)
            ii=np.where(x < -82.86,488,np.where(x < -63.,489,490)).astype(np.int32)
            if 'Teja' in o.name:ii+=10000
        else:
            ii=np.ones(len(t),dtype=np.int32)
            if 'Oeste_ensayo' in o.name:ii[:]=2
            elif any(u in o.name for u in ['Fueros_ensayo','Bajada_ensayo']):ii[:]=3
        tri.append(t);indices.append(ii)
    return np.ascontiguousarray(np.concatenate(tri),dtype=np.float64),np.ascontiguousarray(np.concatenate(indices),dtype=np.int32)
def raster(comp,d,g):
    t,k=g
    x,y,z,a,e,g=d['pose']
    w,h=d['tamano_px']
    r=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(g,3,'Y')@Matrix.Rotation(e,3,'X')
    cam=np.ascontiguousarray(np.vstack(([x,y,z],np.array(r).T[[0,2,1]])),dtype=np.float64)
    o=np.empty((h,w),dtype=np.int32)
    inv=np.empty((h,w),dtype=np.float64)
    comp(len(k),t.ctypes.data,k.ctypes.data,w,h,cam.ctypes.data,d['focal_px'],.025,3500.,o.ctypes.data,inv.ctypes.data)
    return o,inv
def medir():
    comun=grupo([o for o in s.objects if o.type=='MESH'and not o.hide_render and o not in archivados+nuevos],'comun')
    antes=grupo(archivados,'previo');despues=grupo(nuevos,'nuevo')
    salida={}
    with tempfile.TemporaryDirectory()as tmp:
        so=Path(tmp)/'presencia.so'
        cpp=base.parents[1]/'Geometria/Presencia/proyeccion.cpp'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(cpp),'-o',str(so)],check=True)
        comp=ctypes.CDLL(str(so)).evaluar
        I=ctypes.c_int;P=ctypes.c_void_p;D=ctypes.c_double
        comp.restype=None;comp.argtypes=[I,P,P,I,I,P,D,D,D,P,P]
        for nombre,q in leer('Camaras.json').items():
            c,h=raster(comp,q,comun)
            u,a=raster(comp,q,antes)
            v,b=raster(comp,q,despues)
            e=np.where(a>h,u,c);r=np.where(b>h,v,c)
            afectado=r>3
            perdidas=e[afectado]
            def suma(x):return int(np.sum(x))
            oculta_pretil=suma(perdidas==3)
            oculta_oeste=suma(perdidas==2)
            vista=dict(ancho=afectado.shape[1],alto=afectado.shape[0],pixeles_previo=suma(e>3),pixeles_lote=suma(afectado),
                porcentaje_imagen=round(100*afectado.mean(),4),cubierta=suma(r>10000),oculta_px_oeste=oculta_oeste,oculta_px_bajada_o_pretil=oculta_pretil,
                detalle_mayor_0490_px=suma(r%10000==490),detalle_menor_0488_0489_px=suma(np.isin(r%10000,[488,489])))
            salida[nombre]=vista
            print(nombre,vista['pixeles_previo'],vista['pixeles_lote'],vista['porcentaje_imagen'],oculta_oeste,oculta_pretil,flush=True)
    return salida
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
r=dict(escena=sha(bpy.data.filepath),ladera=sha(base/'Fachadas.glb'),oeste=sha(base.parents[1]/'Trigo/Oeste_ensayo.glb'),
       criterio='Primer impacto opaco. Blender, escena 03. Se añade en memoria el estado de Oeste indicado. Sin personajes. Los dos cuerpos menores se cuentan como una unidad.',prueba=medir())
(base/'Incidencia.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
