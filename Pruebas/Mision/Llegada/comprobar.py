"""Partidas y lecturas del mismo HTML local. Restablecimiento por Ajustes entre recorridos."""
import sys,os
sys.dont_write_bytecode=True
from pathlib import Path
from jugada import Juego,abrir,sync_playwright,sha,aventura,D
from recargas import verificar
from juntos import viaje,normal
from lecturas import resumen
def ejecutar(html):
    os.environ['MESA']='1';os.environ['LP_NUM_THREADS']='1'
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    previo=sha(html)
    with sync_playwright()as pw:
        b,p=abrir(pw,960,540,qs='?qa=1&inicio=1',game=html.resolve())
        try:
            for i,funcion in enumerate([aventura,verificar,viaje]):
                q=Juego(p,D)
                if i:q.nueva('Reinicio desde Ajustes')
                q.inicializar(html,'recargas' if funcion==verificar else 'aventura')
                q.informe['archivos']['comprobar.py']=sha(D/'comprobar.py')
                q.informe['archivos']['lecturas.py']=sha(D/'lecturas.py')
                assert previo==sha(html)
                funcion(q)
                if funcion==viaje:
                    q.informe['archivos']['juntos.py']=sha(D/'juntos.py')
                    q.terminar('UnViaje.json')
                    normal(q)
                    q.terminar('UnViaje.json')
                    resumen(D/'UnViaje.json','LecturasUnViaje.json')
                    print('Reapertura normal',q.informe['apertura_sin_qa']['revision'],flush=True)
        finally:b.close()
    assert previo==sha(html)
if __name__=='__main__':ejecutar(Path(sys.argv[1]).resolve())
