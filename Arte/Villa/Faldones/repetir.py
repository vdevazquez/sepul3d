"""Reproduce sin sobrescribir las entregas. Requiere el puente del terreno del hito 06
o la exportación equivalente de coser.py con su relieve de referencia.
"""
from pathlib import Path
import sys,os,subprocess
from time import perf_counter
def generar(nube,historico,nir,relieve,terreno,out):
    d=Path(__file__).resolve().parent
    out.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ,OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',RAYON_NUM_THREADS='1')
    inicio=perf_counter()
    def etapa(k,*args):
        print(k,round(perf_counter()-inicio,1),flush=True)
        with (out/(k+'.log')).open('wb')as f:
            subprocess.run([sys.executable,'-B',d/(k+'.py'),*args],env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
    etapa('muestras',nube,historico,out)
    etapa('planos',out,out/'A')
    etapa('enjutas',out,out/'B')
    etapa('red',out,out/'B',relieve)
    etapa('refinar',out,out/'B',relieve)
    etapa('escalones',out,out/'C')
    etapa('concordancia',out,out/'D',relieve)
    etapa('complemento',nube,nir,out)
    etapa('suplementaria',out,out/'E',relieve)
    etapa('anexos',out,out/'F',relieve)
    etapa('tintos',out,out/'F')
    etapa('contacto',out,out/'G',terreno)
    etapa('generar',out,out/'G')
    etapa('comprobar',out,out/'G')
    for s in ('Capa','Resumen','Inventario','Indices','Cotejo','Detalle'):
        p=s+'.json'
        if (d/p).exists():assert (out/'G'/p).read_bytes()==(d/p).read_bytes(),p
    print('Geometría e inventario cotejados',round(perf_counter()-inicio,1))
if __name__=='__main__':generar(*[Path(t).resolve()for t in sys.argv[1:]])
