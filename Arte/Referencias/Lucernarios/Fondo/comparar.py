"""Primer impacto opaco sobre el conjunto 03 con y sin el ajuste."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from lectura import *
with tempfile.TemporaryDirectory()as tmp:
    so=Path(tmp)/'presencia.so'
    cpp=base.parents[2]/'Geometria/Presencia/proyeccion.cpp'
    subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(cpp),'-o',str(so)],check=True)
    comp=ctypes.CDLL(str(so)).evaluar
    I=ctypes.c_int;P=ctypes.c_void_p;D=ctypes.c_double
    comp.restype=None;comp.argtypes=[I,P,P,I,I,P,D,D,D,P,P]
    campo={}
    for key,d in leer(base/'Camaras.json').items():
        _,m=raster(comp,d,*g)
        a,p=raster(comp,d,*u);b,q=raster(comp,d,*v)
        a[p<=m]=0;b[q<=m]=0
        r=dict(visibles_antes=int(np.count_nonzero(a)),visibles_ahora=int(np.count_nonzero(b)),
               parte_antes_ahora={str(i):[int(np.count_nonzero(a%10000==i)),int(np.count_nonzero(b%10000==i))]for i in ids if np.any(a%10000==i) or np.any(b%10000==i)},
               tapas_planas_antes=int(np.count_nonzero(a>=10000)),teja_ahora=int(np.count_nonzero(b>=10000)),
               pixeles_liberados=int(np.count_nonzero((a>0)&(b==0))),pixeles_cubiertos_nuevos=int(np.count_nonzero((b>0)&(a==0))),
               camara_a_menos_de_25cm_de_la_nueva_malla=bool((q>4.).any()))
        r['rectangulos_de_control_px']={}
        for i in ids:
            y,x=np.where((a%10000==i)|(b%10000==i))
            if len(y):
                r['rectangulos_de_control_px'][str(i)]=[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]
        campo[key]=r
        print(key,r['visibles_antes'],r['visibles_ahora'],r['teja_ahora'],r['parte_antes_ahora'],flush=True)
out=dict(sha256_Estudio=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
         sha256_malla=hashlib.sha256((base/'Cubiertas.glb').read_bytes()).hexdigest(),
         triangulos_comunes=len(g[1]),triangulos_previos=len(u[1]),triangulos_nuevos=len(v[1]),lecturas=campo)
(base/'Oclusiones.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
