"""Preguntar en la fila antes de callar y a siete personas el día siguiente."""
import argparse,sys
sys.dont_write_bytecode=True
from pathlib import Path
from control import Control,BASE,sha,limitar,sync_playwright,firma
from itinerario import puesta,girar,copia

class Cola(Control):
    def hablar(self,numero,hornada,acceso,marca):
        id='fila'+str(numero)
        cerca=self.js('game.w.enLaFila()')
        t=next((v for v in cerca if v['id']==id),None)
        assert t and t['turno']==hornada and not t['anotada'],(id,cerca,self.leer()['p'])
        antes=self.js('game.w.data.s')
        if acceso=='ines':
            self.abrir('ines')
            self.clic('Hablar con la gente de la fila')
        elif acceso=='otra':self.clic('Oír a otra persona de la fila')
        else:
            if acceso=='directo':assert not self.leer()['cerca']
            self.tecla('e')
            boton=self.p.locator('#sheet:not([hidden]) button[data-n]').filter(has_text='Hablar con la gente de la fila')
            if boton.count():
                assert acceso!='directo'
                self.clic('Hablar con la gente de la fila')
        if self.js("game.menu==='pick'"):self.clic(t['nombre']+' · '+t['rasgo'])
        panel=self.leer()['panel']
        assert t['nombre'] in panel and t['saludo'] in panel and t['pregunta'] in panel,panel
        self.decidir(id,'escuchar',t['pregunta'])
        despues=self.js('game.w.data.s')
        evento=despues['historial'][-1]
        assert evento['hornada']==hornada
        assert despues['historial'][:-1]==antes['historial']
        for k in antes:
            if k not in ('historial','revision'):assert antes[k]==despues[k],k
        d=self.marca(marca)
        assert t['respuesta'] in d['panel'] and 'Me han dicho' in d['panel']
        assert not self.p.locator('#sheet button[data-n]').filter(has_text=t['pregunta']).count()
        self.d['declaraciones'].append(dict(id=id,nombre=t['nombre'],turno=hornada,acceso=acceso,metros=t['metros'],
            revision=despues['revision'],pregunta=t['pregunta'],respuesta=t['respuesta']))
        self.guardar()
        return t

    def releer(self,v):
        self.clic('Volver al puesto de Inés')
        estado=self.js('game.w.data')
        self.clic('Hablar con la gente de la fila')
        if self.js("game.menu==='pick'"):
            opcion=v['nombre']+' · '+v['rasgo']
            assert 'Anotado' in self.boton(opcion).inner_text()
            self.clic(opcion)
        assert v['respuesta'] in self.leer()['panel']
        assert not self.p.locator('#sheet button[data-n]').filter(has_text=v['pregunta']).count()
        assert self.js('game.w.data')==estado

    def recorrido(self):
        self.d['controles']['fila.py']=sha(__file__)
        self.d['declaraciones']=[]
        self.importar();puesta(self)
        self.marca('01_Comienzo')
        self.andar(21);self.andar([[27,-38.5]])
        girar(self)
        a=self.hablar(0,'abierta','ines','02_Antes')
        self.releer(a)
        self.cerrar()
        self.tecla('t')
        self.decidir('descanso','callar','Callar hasta mañana')
        self.tiempo(6.6)
        self.tecla('j');self.libro('falta')
        assert 'Escuchar a los vecinos del Trigo.' in self.marca('03_Preguntar')['panel']
        self.cerrar()
        b=self.hablar(0,'silencio','ines','04_Despues')
        assert b['respuesta']!=a['respuesta']
        self.releer(b)
        self.hablar(1,'silencio','otra','05_Mencia')
        self.cerrar()
        self.andar([[26,-40.4],[24,-40.2]])
        girar(self,yaw=.1,pitch=.35,zoom=4.25)
        self.hablar(2,'silencio','proximidad','06_Catalina')
        self.hablar(3,'silencio','otra','07_Nuno')
        self.hablar(4,'silencio','otra','08_Gil')
        self.cerrar()
        self.andar([[22,-41]])
        self.hablar(5,'silencio','proximidad','09_Alda')
        self.cerrar()
        self.andar([[19.55,-40.4]])
        girar(self,yaw=1.25,pitch=.35,zoom=4)
        self.hablar(6,'silencio','directo','10_Ruy')
        self.cerrar()
        self.tecla('j');self.libro('falta')
        assert 'Escuchar a los vecinos del Trigo.' not in self.marca('11_Escuchados')['panel']
        copia(self,'12_Memoria')
        self.tecla('j');self.libro('dicho')
        diario=self.marca('13_Ocho_recuerdos')['panel']
        for voz in self.d['declaraciones']:
            assert diario.count(voz['nombre']+' · «'+voz['respuesta']+'»')==1
        self.cerrar()
        self.tecla('t')
        self.decidir('descanso','noche','Esperar hasta las nueve de la noche')
        self.tiempo(.35)
        assert not self.js('game.w.enLaFila()')
        assert not self.leer()['cerca']
        self.tecla('e')
        z=self.marca('14_Puesto_cerrado')
        assert not z['menu'] and z['cola']==0 and not z['abierto']
        assert z['sacos']==dict(S1='corral',S2='corral') and z['adelanto']=='cancelado'
        hist=self.js('game.w.data.s.historial')[self.hist:]
        assert [e['accion'] for e in hist]==['escuchar','callar']+['escuchar']*7+['noche']
        self.d['contadores']=self.js('toma.adios()')
        self.d['fin']=firma(self.js('game.w.data'))
        assert self.d['contadores']['n']==self.n*self.cada and not self.d['errores']
        self.guardar()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('juego',type=Path)
    p.add_argument('destino',type=Path)
    p.add_argument('--partida',type=Path,default=BASE/'Mision/Llegada/Estados/libre_15.json')
    p.add_argument('--fotos',nargs='*')
    p.set_defaults(via='silencio',ancho=1152,alto=648,fps=30,sin_msaa=False,fuera=False,reiniciar=True)
    ops=p.parse_args()
    limitar()
    with sync_playwright() as pw:Cola(pw,ops).ejecutar()
