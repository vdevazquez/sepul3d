"""Prueba de los dos desenlaces elegidos a través de las opciones del HTML."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
from math import dist
import json,base64,time,os,hashlib
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
from browser import BASE,abrir,sync_playwright
from toma import sha
import itinerario,encuentro

PARTIDAS={
    '06_Antes_de_elegir':'01_Tres_caminos',
    '07_Amanece':'02_Menos_pan',
    '08_Junto_al_cantero':'03_La_bolsa_del_cantero',
    '12_Fin':'04_La_palabra_de_Beltran'
}

def guardar(f,data):
    nuevo=f.with_suffix('.parcial')
    nuevo.write_text(json.dumps(data,indent=1,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8')
    nuevo.replace(f)

def limitar():
    if not __debug__:raise RuntimeError('La comprobación requiere Python sin -O')
    if hasattr(os,'sched_setaffinity'):
        actual=sorted(os.sched_getaffinity(0))
        os.sched_setaffinity(0,{actual[0]})
    for k in ('LP_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
    os.environ.setdefault('MESA','1')

def firma(d):
    return hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

class Control:
    def __init__(self,pw,op):
        self.op=op;self.via=op.via
        self.fps=op.fps;self.cada=60//op.fps
        self.reiniciar=op.reiniciar
        self.raiz=op.destino.resolve();self.raiz.mkdir(exist_ok=True,parents=True)
        self.salida=self.raiz/'Recorrido.json'
        self.juego=op.juego.resolve()
        p=BASE/'Mision'
        self.json=(op.partida or (p/'Llegada/Estados/libre_15.json' if self.via=='silencio' else p/'Partidas/02_Antes_del_pacto.json')).resolve()
        self.t0=time.monotonic();self.n=0;self.previos=True;self.fotos=set(op.fotos or [])
        self.base=dict(version=1,ruta=self.via,html=sha(self.juego),partida=self.json.name,sha_partida=sha(self.json),
            fps_salida=self.fps,Hz_simulacion=60,ancho=op.ancho,alto=op.alto,recarga_intermedia=op.reiniciar,
            controles={f.name:sha(f) for f in (D/'guion.js',D/'itinerario.py',D/'control.py',BASE/'browser.py')})
        if self.via=='pacto':
            for f in ('encuentro.py','maniobras.py'):
                self.base['controles'][f]=sha(D/f)
        if getattr(op,'beltran',False):
            assert op.via=='silencio'
            self.base['beltran']=True
            self.base['controles']['encuentro.py']=sha(D/'encuentro.py')
        self.d={**self.base,'modo':'Entradas de teclado, ratón y controlador de marcha del juego a 60 Hz en Chromium. Las aproximaciones se guían mediante World.startWalk. Este informe no mide rendimiento.',
            'entradas':[],'tramos':[],'fotos':{},'eventos':[],'cambios':[],'recargas':[],'errores':[]}
        self.b,self.p=abrir(pw,op.ancho,op.alto,qs='?qa=1'+('&sinMSAA' if op.sin_msaa else ''),game=self.juego)
        self.d['navegador']=self.b.version
        self.p.set_default_timeout(210000)
        self.p.on('pageerror',lambda e:self.d['errores'].append(str(e)))
        self.cdp=self.p.context.new_cdp_session(self.p)
        self.js=self.p.evaluate
    def guardar(self):
        self.d.update(cuadros=self.n,duracion_s=self.n/self.fps,t_proceso_s=round(time.monotonic()-self.t0,3))
        guardar(self.salida,self.d)
    def listo(self):
        self.p.wait_for_function('!!window.game&&game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos')
        self.js((D/'guion.js').read_text())
        self.js('game.audio.enabled=false')
        ajustes=self.js("""()=>{
            const gl=game.stage.renderer.getContext()
            return {modelos:game.totalModelos,msaa:gl.getContextAttributes().antialias,
              navegador:gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),
              resolucion:[gl.drawingBufferWidth,gl.drawingBufferHeight],sombras:game.opt.light,porte:game.opt.porte}
        }""")
        assert ajustes['porte'] and ajustes['sombras'] and ajustes['resolucion']==[self.op.ancho,self.op.alto]
        if 'ajustes' in self.d:assert self.d['ajustes']==ajustes
        self.d['ajustes']=ajustes
    def leer(self):return self.js('toma.foto()')
    def importar(self):
        self.listo()
        ini=json.loads(self.json.read_bytes())
        self.tecla('h')
        with self.p.expect_file_chooser() as selector:self.clic('Importar JSON')
        selector.value.set_files(self.json)
        self.p.wait_for_function("!game.menu||(!document.querySelector('#message').hidden&&document.querySelector('#message').textContent.includes('No se pudo leer'))")
        assert not self.js('game.menu'),('El HTML rechazó la partida',self.json,self.d['html'],self.leer()['mensaje'])
        actual=self.js('game.w.data')
        assert actual==self.js('game.read("auto")')
        for k in ('s','p','m','t'):assert ini[k]==actual[k],k
        self.d['preparacion']=dict(plano_origen=ini['plano'],plano_juego=actual['plano'],estado=self.leer())
        print('Inicio',self.via,self.d['ajustes'],flush=True)
    def empezar(self):
        self.d['preparacion'].update(contadores=self.js('toma.adios()'),entradas=self.d['entradas'],tramos=self.d['tramos'])
        self.d['entradas']=[];self.d['tramos']=[]
        self.d['previa']=firma(self.js('game.w.data'))
        self.hist=len(self.js('game.w.data.s.historial'))
        self.previos=False;self.n=0
        self.js('()=>{toma.restaurar();game.hud(true)}')
    def recargar(self,nombre):
        estado=self.js('game.w.data')
        cont=self.js('toma.adios()')
        self.p.reload(timeout=210000)
        self.listo()
        assert self.js('game.read("auto")')==estado
        self.js('game.resume(game.read("auto"))')
        despues=self.js('game.w.data')
        assert estado['s']==despues['s'] and estado['t']==despues['t'] and estado['p']==despues['p'] and estado['m']==despues['m']
        self.js('x=>toma.restaurar(x)',cont)
        self.d['recargas'].append(dict(nombre=nombre,cuadro=self.n,revision=estado['s']['revision'],antes=firma(estado),
            despues=firma(despues),auto_identico=True,estado_identico=estado==despues,estado_mision_identico=True))
        self.guardar()
    def tecla(self,k,accion='press'):
        assert accion in ('press','down','up')
        getattr(self.p.keyboard,accion)(k)
        self.d['entradas'].append([self.n,accion,k])
    def rueda(self,n):
        self.p.mouse.move(self.op.ancho*.38,self.op.alto*.51)
        z=self.js('game.w.data.zoom')
        self.p.mouse.wheel(0,n)
        self.p.wait_for_function('z=>Math.abs(game.w.data.zoom-z)<.0021',arg=z+.004*n,timeout=8000)
        self.d['entradas'].append([self.n,'rueda',n])
    def boton(self,texto):
        opciones=self.p.locator('#sheet:not([hidden]) button[data-n]').filter(has_text=texto)
        assert opciones.count()==1,(texto,self.leer()['panel'])
        return opciones
    def senalar(self,texto):
        self.boton(texto).hover()
        self.d['entradas'].append([self.n,'señalar',texto])
    def clic(self,texto):
        self.boton(texto).click()
        self.d['entradas'].append([self.n,'clic',texto])
    def cerrar(self):
        if self.js('game.menu'):self.tecla('Escape')
        assert not self.js('game.menu')
    def abrir(self,id):
        assert id in self.leer()['cerca'],self.leer()
        self.tecla('e')
        if self.js("game.menu==='pick'"):
            self.tiempo(.45)
            self.clic({'ines':'Inés','sol':'Sol','corral':'Corral'}[id])
        assert self.js("game.menu==='talk'"),self.leer()
    def libro(self,id):
        self.p.locator(f'#sheet button[aria-controls="diario_{id}"]').click()
        self.d['entradas'].append([self.n,'diario',id])
    def comprobar(self,id,k,revision):
        s=self.js('game.w.data.s')
        accion=s['historial'][-1]
        assert (s['revision'],accion['accion'],accion['id'])==(revision+1,k,id),(s['revision'],accion,k,id,self.leer())
        auto=self.js('game.read("auto").s')
        for p in ('revision','historial','sacos','pacto','resolucion','deuda','adelanto','trabajo','dia','ramal'):
            assert auto[p]==s[p],(p,auto[p],s[p])
        self.d['cambios'].append(dict(cuadro=self.n,evento=accion,revision=s['revision'],sacos=s['sacos'],deuda=s['deuda'],
                                      estado=s['resolucion'],oferta=self.js('game.w.state.oferta'),dia=s['dia']))
        self.guardar()
    def decidir(self,id,k,texto,porte=False,marca=None):
        s=self.js('game.w.data.s')
        self.clic(texto)
        if porte:
            assert self.js('!!game.stage.porte') and self.js('game.w.data.s')==s
            duracion=self.leer()['porte']
            assert 2.5<duracion<18,duracion
            self.marca(marca+'_inicio')
            self.tiempo(duracion*.5)
            self.marca(marca+'_mitad')
            assert self.js('game.w.data.s')==s
            self.avanzar(self.fps*19,'porte')
            assert not self.js('game.stage.porte')
        self.comprobar(id,k,s['revision'])
    def foto(self,nombre):
        self.js('cada=>toma.dibujar({cada})',self.cada)
        jpg=self.jpeg()
        f=self.raiz/(nombre+'.jpg')
        f.write_bytes(jpg)
        self.d['fotos'][f.name]=sha(f)
        if self.base.get('beltran') or self.via=='pacto':
            self.d.setdefault('proyecciones',{})[nombre]=encuentro.proyectar(self)
    def jpeg(self):
        b=self.cdp.send('Page.captureScreenshot',dict(format='jpeg',quality=93,fromSurface=True))
        raw=base64.b64decode(b['data'],validate=True)
        assert raw[:2]==b'\xff\xd8' and raw[-2:]==b'\xff\xd9'
        return raw
    def marca(self,nombre):
        self.js('game.hud(true)')
        if nombre in self.fotos or '*' in self.fotos:self.foto(nombre)
        e=self.leer()
        assert e['pasos']==self.n*self.cada
        self.d['eventos'].append(dict(nombre=nombre,cuadro=self.n,segundo=self.n/self.fps,**e))
        if getattr(self.op,'copias',False) and nombre in PARTIDAS:
            assert self.base.get('beltran') and not e['porte'] and not e['marcha']
            destino=self.raiz/'Partidas'/(PARTIDAS[nombre]+'.json')
            destino.parent.mkdir(exist_ok=True)
            # Mismo contenido y codificación que el Blob de H → Exportar JSON.
            estado=self.js('JSON.stringify(game.w.data)')
            assert json.loads(estado)==self.js('game.w.data')
            destino.write_bytes(estado.encode('utf-8'))
            self.d.setdefault('copias',{})[nombre]=dict(archivo=destino.name,sha256=sha(destino),
                cuadro=self.n,revision=e['revision'],ojo=self.js('game.opt.eye'))
        print(nombre,round(self.n/self.fps,3),e['menu'],e['estado'],e['revision'],e['pan'],e['cola'],flush=True)
        self.guardar()
        return e
    def avanzar(self,n,fin=None):
        while n>0:
            m=min(n,4*self.fps)
            repite,activo=self.js('x=>toma.avanzar(x)',dict(fotogramas=m,cada=self.cada,fin=fin))
            self.n+=repite
            n-=repite
            if fin and not activo:return
        assert not fin,('Fuera de tiempo',fin,self.leer())
    def tiempo(self,seg):self.avanzar(round(seg*self.fps))
    def andar(self,destino):
        inicio=self.leer()
        vuelta=self.js('d=>toma.objetivo(d)',destino)
        n=self.n
        self.avanzar(self.fps*180,'andar')
        fin=self.leer()
        error=dist(vuelta['objetivo'],fin['p'])
        assert error<.8 and not fin['marcha'],(destino,fin)
        self.d['tramos'].append(dict(cuadro_inicio=n,cuadro_fin=self.n,guia=destino,llegada=fin['p'],error=error,metros=fin['metros']-inicio['metros'],
            carga=fin['conCarga']-inicio['conCarga'],**vuelta))
        self.guardar()
    def recorrido(self):
        self.importar()
        itinerario.puesta(self)
        actos=getattr(itinerario,self.via)(self)
        real=self.js('game.w.data.s.historial')[self.hist:]
        assert tuple(e['accion'] for e in real)==actos
        self.d['contadores']=self.js('toma.adios()')
        self.d['fin']=firma(self.js('game.w.data'))
        assert self.d['contadores']['n']==self.n*self.cada
        assert not self.d['errores'],self.d['errores']
        self.guardar()
    def final(self):
        self.recargar('fin')
        if self.op.fuera:self.exterior()
        assert not self.d['errores']
        self.d['apta']=True
        self.guardar()
        print('Duración',self.n/self.fps,'s. Metros',round(self.d['contadores']['m'],3),'Recargas',len(self.d['recargas']),flush=True)
    def exterior(self):
        """Comprobación adicional después del final y de la recarga real."""
        d,n,salida=self.d,self.n,self.salida
        self.d=dict(entradas=[],tramos=[],eventos=[],fotos={},previa=d['fin'],errores=d['errores'])
        self.salida=self.raiz/'Exterior.json'
        try:
            self.n=0
            self.js('toma.restaurar()')
            self.andar([21] if self.via=='silencio' else [[54.5,-18.5],53.8])
            self.andar(101)
            self.tiempo(.5)
            self.tecla('j')
            self.libro('falta')
            fuera=self.marca('Fuera_del_Trigo')
            assert fuera['revision']==d['eventos'][-1]['revision']
            assert fuera['lugar'] and 'Plaza' not in fuera['lugar'],fuera['lugar']
            d['fuera_de_plaza']=self.d
        finally:
            self.d,self.n,self.salida=d,n,salida
    def ejecutar(self):
        try:
            self.recorrido()
            self.final()
        finally:
            self.guardar()
            self.b.close()

def opciones():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('juego',type=Path)
    parser.add_argument('via',choices=['silencio','pacto'])
    parser.add_argument('destino',type=Path)
    parser.add_argument('--fps',type=int,default=30,choices=[10,12,15,20,30,60])
    parser.add_argument('--ancho',type=int,default=1152)
    parser.add_argument('--alto',type=int,default=648)
    parser.add_argument('--partida',type=Path)
    parser.add_argument('--sin-msaa',action='store_true')
    parser.add_argument('--reiniciar',action='store_true',help='Recargar Chromium después de hacer una copia dentro del juego.')
    parser.add_argument('--fuera',action='store_true',help='Tras la recarga final, comprobar el diario en Barbacana.')
    parser.add_argument('--beltran',action='store_true',help='En silencio, escuchar también al cantero y comprobar su respuesta al recuperar.')
    parser.add_argument('--copias',action='store_true',help='Guardar cuatro instantes importables del recorrido con Beltrán.')
    parser.add_argument('--fotos',nargs='*',help='Nombres de eventos. * toma todos los encuadres.')
    return parser

if __name__=='__main__':
    ops=opciones().parse_args()
    if ops.copias:assert ops.beltran,'Las cuatro copias pertenecen al ensayo --beltran.'
    limitar()
    with sync_playwright() as pw:Control(pw,ops).ejecutar()
