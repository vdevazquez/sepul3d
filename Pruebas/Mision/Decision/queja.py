"""Contrastar el tercer amanecer por testimonio y queja pública ante Lope."""
import sys
sys.dont_write_bytecode=True
import argparse
from pathlib import Path
from control import Control,limitar,sync_playwright,BASE,sha,firma
from itinerario import girar,copia

class Publica(Control):
    def recorrido(self):
        self.d['controles']['queja.py']=sha(__file__)
        self.importar()
        self.tiempo(4.5)
        self.empezar()
        a=self.marca('01_Testimonio')
        f=self.js('game.w.data.s.hechos')
        assert a['estado']=='abierta' and f['Testigo'] and f['MarcaCorral'] and f['Confesion']
        assert a['sacos']==dict(S1='corral',S2='corral') and not a['pacto']
        confianza=self.js('game.w.data.s.confianza.sancha')
        self.tecla('j');self.libro('dicho')
        assert 'Sancha vio a Martín apartar dos sacos.' in self.marca('02_Sancha')['panel']
        self.libro('falta')
        assert 'Lope escucha' in self.marca('03_Alternativas')['panel']
        self.cerrar()
        self.andar(160)
        girar(self,yaw=-.35,pitch=.33,zoom=4.2)
        for i in range(90):
            if 'lope' in self.leer()['cerca']:break
            self.tiempo(.5)
        assert 'lope' in self.leer()['cerca']
        self.tecla('e')
        if self.js("game.menu==='pick'"):self.clic('Lope')
        nombre='Hacer pública la deuda'
        self.senalar(nombre)
        b=self.marca('04_Ante_Lope')
        self.tiempo(4)
        self.decidir('lope','queja',nombre)
        c=self.marca('05_Restitucion')
        assert 'Lope ordenó devolver' in c['mensaje']
        assert c['estado']=='publica' and c['p']==b['p'] and c['sacos']==dict(S1='horno',S2='horno')
        assert (c['dia'],c['pan'],c['cola'],c['adelanto'])==(2,14,1,'disponible')
        assert self.js('game.w.data.s.confianza.sancha')==confianza-1
        assert self.js('game.w.state.clienteSancha') is False
        self.tiempo(7)
        self.tecla('j');self.libro('dicho')
        assert 'Sancha perdió un cliente.' in self.marca('06_Un_cliente_menos')['panel']
        self.libro('falta');self.marca('07_Fuera')
        self.cerrar()
        self.andar(21);self.andar([[27,-38.5]])
        girar(self)
        self.tecla('j');self.libro('falta')
        assert self.marca('08_En_el_Trigo')['lugar']=='Plaza del Trigo'
        self.cerrar()
        self.abrir('ines')
        etiqueta='Aceptar el porte y cobrar el adelanto'
        self.senalar(etiqueta)
        z=self.marca('09_Propuesta')
        assert '14 hogazas · 1 en la fila' in z['panel']
        self.decidir('ines','aceptar',etiqueta)
        cierre=self.marca('10_Cobro')
        assert cierre['trabajo']=='Porte de Inés con adelanto cobrado' and cierre['adelanto']=='cobrado'
        self.tiempo(4)
        copia(self,'11_Copia')
        fin=self.marca('12_Fin')
        assert fin['revision']==a['revision']+2 and fin['sacos']==c['sacos']
        assert [e['accion'] for e in self.js('game.w.data.s.historial')[self.hist:]]==['queja','aceptar']
        self.d['contadores']=self.js('toma.adios()')
        self.d['fin']=firma(self.js('game.w.data'))
        assert self.d['contadores']['n']==self.n*self.cada and not self.d['errores']
        self.guardar()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('juego',type=Path)
    parser.add_argument('destino',type=Path)
    parser.add_argument('--partida',type=Path,default=BASE/'Mision/Llegada/Estados/libre_15.json')
    parser.add_argument('--reiniciar',action='store_true')
    parser.add_argument('--fotos',nargs='*')
    parser.set_defaults(via='queja',ancho=1152,alto=648,fps=30,sin_msaa=False,fuera=False)
    ops=parser.parse_args()
    limitar()
    with sync_playwright() as pw:Publica(pw,ops).ejecutar()
