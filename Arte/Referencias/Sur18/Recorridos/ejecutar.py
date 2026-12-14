"""Contrasta en Node la cámara del soportal, las órdenes de marcha y la proyección del plano."""
from pathlib import Path
import argparse,os,subprocess,sys
D=Path(__file__).resolve().parent
def ejecutar(salida,comparar):
    ambiente=os.environ.copy()
    for nombre in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
        ambiente[nombre]='1'
    def lanzar(destino,archivo,*argumentos):
        nombre=Path(archivo).resolve()
        interprete=sys.executable if nombre.suffix=='.py'else 'node'
        subprocess.run([interprete,str(nombre),*map(str,argumentos)],cwd=destino,env=ambiente,check=True)
    def caso(carpeta,previa=False):
        carpeta.mkdir(exist_ok=True,parents=True)
        opciones=['--previa']if previa else []
        modos=['Marcha','Cruce','Extremo']
        lanzar(carpeta,D/'bordes.mjs')
        for modo in modos:
            lanzar(carpeta,D/'mandos.mjs',modo,*opciones)
            if modo=='Marcha':
                lanzar(carpeta,D/'cambios.mjs',modo)
                lanzar(carpeta,D/'encuadrar.py',modo)
            else:
                lanzar(carpeta,D/'transicion.py',modo)
        lanzar(carpeta,D/'mapa.mjs')
        lanzar(carpeta,D.parent/'recorte.py','.', '--modos',*modos,'--salida','Recorte.json')
        lanzar(carpeta,D/'brazos.py',*modos)
        lanzar(carpeta,D/'resumen.py')
    a=salida/'Anterior'
    b=salida/'Ajustado'
    caso(b)
    if comparar:
        caso(a,True)
        lanzar(salida,D/'comparar.py',a,b)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('salida',type=Path,help='Carpeta temporal de resultados')
    ap.add_argument('--comparar',action='store_true',help='Repetir la muestra sin amortiguar el cabeceo dentro del soportal')
    args=ap.parse_args()
    ejecutar(args.salida.resolve(),args.comparar)
