"""Repetir un porte aislado desde el JSON previo a E sin alterar la posición ni la animación."""
from math import ceil
from pathlib import Path
import argparse,sys
sys.dont_write_bytecode=True
from control import Control,sha,limitar,sync_playwright,guardar,firma
from oclusiones import medir
from lector_porte import Sonda,opciones_sonda

class Gesto(Control):
    def recorrido(self):
        self.d['controles']['gesto.py']=sha(__file__)
        self.d['hz_geometria']=self.op.hz_geometria
        self.d['contactos']={}
        self.importar()
        self.empezar()
        sonda=Sonda(self)
        sonda.preparar()
        k=self.json.stem
        assert k in ('cargarS1','descargarS1','cargarS2','descargarS2')
        cargar=k.startswith('cargar')
        id='corral' if cargar else 'ines'
        i=k[-1]
        opcion=('Cargar' if cargar else 'Entregar')+' el saco de la '+('izquierda' if i=='1' else 'derecha')
        inicio=self.marca('Antes_de_E')
        self.js('toma.dibujar({cada:1,ocultar:true})')
        self.abrir(id)
        self.clic(opcion)
        assert self.js('!!game.stage.porte')
        h=self.js('game.stage.porte.inspeccion.marcas')
        self.d['marcas']=h
        self.d['duracion_porte_s']=duracion=self.leer()['porte']
        limite=ceil(duracion*60)-1
        fotos={round(s*60) for s in self.op.instantes}
        assert all(0<=n<=limite for n in fotos)
        pasos=set(range(0,limite+1,60//self.op.hz_geometria))|{limite}
        muestras=self.d['contactos'][k]=[]
        antes=0
        for n in sorted(pasos|fotos):
            self.avanzar(n-antes)
            antes=n
            if n in fotos:self.foto(k+f'_{n:04}pasos')
            else:self.js('toma.dibujar({cada:1,ocultar:true})')
            if n in pasos:muestras.append(sonda.leer())
        assert self.leer()['revision']==inicio['revision']
        self.avanzar(3,'porte')
        self.comprobar(id,k,inicio['revision'])
        self.marca('Tras_el_porte')
        self.d['contadores']=self.js('toma.adios()')
        self.d['fin']=firma(self.js('game.w.data'))
        assert self.d['contadores']['n']==self.n and not self.d['errores']
        informe=medir(muestras)
        guardar(self.raiz/'Geometria.json',informe)
        print(k,len(muestras),'muestras',informe['rayos'],'·',len(informe['intersecciones']),'muestras con intersección.',flush=True)

    def final(self):
        if self.reiniciar:return super().final()
        self.d['apta']=True
        self.guardar()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('juego',type=Path)
    p.add_argument('partida',type=Path)
    p.add_argument('destino',type=Path)
    p.add_argument('--hz-geometria',type=int,default=10,choices=[5,10,15,20,30,60])
    opciones_sonda(p)
    p.add_argument('--instantes',type=float,nargs='*',default=[],help='Segundos desde el clic para las capturas.')
    p.add_argument('--reiniciar',action='store_true')
    p.set_defaults(via='pacto',ancho=1152,alto=648,fps=60,sin_msaa=False,fuera=False,fotos=[])
    args=p.parse_args()
    limitar()
    with sync_playwright() as pw:Gesto(pw,args).ejecutar()
