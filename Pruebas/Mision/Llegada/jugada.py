"""Entradas reales de menú del HTML local, con pasos fijos de World y cámara sin render continuo."""
from pathlib import Path
import json,sys,os,math,argparse
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
J=D.parent/'Jugador'
sys.path.insert(0,str(J))
from jugador import Partida,abrir,sync_playwright,sha
def leer(p):return json.loads(p.read_text())
def guardar(p,a):p.write_text(json.dumps(a,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
class Juego(Partida):
    def inicializar(self,archivo,modo):
        self.caso=modo
        self.tomar_tiempo=modo=='aventura'
        self.informe.update(caso=modo,html=archivo.name,navegador=self.p.context.browser.version,
            archivos={p.name:sha(p)for p in [archivo, D/'pasos.js',D/'jugada.py',J/'jugador.py',D.parents[1]/'browser.py']},
            lecturas=[],saltos=[],copias=[],diarios=[],tramos=[])
        self.js('()=>{game.audio.enabled=false;game.opt.sound=false}')
        self.p.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=220000)
        self.js((D/'pasos.js').read_text())
        self.informe.update(self.js("""()=>{const g=game.stage.renderer.getContext()
           return {gpu:g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),
            modelos:game.totalModelos,opciones:game.opt,resolucion:[g.drawingBufferWidth,g.drawingBufferHeight]}}"""))
        d=self.js('game.w.data')
        assert d['lab'] and d['p']==[13.25,-45.59] and d['hilo'] and d['entry']==d['s']['revision']==0,d
        print('Arranque libre',self.informe['modelos'],self.informe['gpu'],flush=True)
    def leer(self,tag,selector='#sheet p'):
        if not self.tomar_tiempo or not self.menu():return
        texto=self.js('s=>[...document.querySelectorAll(s)].map(p=>p.innerText).join(" ")',selector)
        palabras=len(texto.split())
        if not palabras:return
        # 230 palabras por minuto y un segundo para considerar la elección.
        # Se ejercita tick con el menú abierto. No se cronometran personas.
        duracion=math.ceil(60*(1+palabras*60/230))
        self.js('n=>leer({duracion:n})',duracion)
        self.informe['lecturas'].append({'concepto':tag,'palabras':palabras,'pasos':duracion,
            'segundo_mundo':round(self.js('game.w.data.t'),4),'texto':texto})
    def diario(self,foto=None):
        self.cerrar();self.tecla('j')
        assert self.menu()=='book'
        self.informe['diarios'].append(dict(self.panel(),caso=self.caso,revision=self.s()['revision']))
        if foto:self.foto(foto)
        self.leer('J','#sheet li,#sheet p')
        self.cerrar()
        return self.informe['diarios'][-1]['detalle']
    def recorrer(self,**kw):
        self.cerrar()
        t=self.js('q=>tramo(q)',kw)
        assert t['error']<.8 and t['salto']<.09 and t['pasos']<36000,t
        if t['via']!='espera':assert t['aviso']=='Fin del recorrido.',t
        self.informe['tramos'].append({'caso':self.caso,**t})
        return t
    def marcha(self,fin,via='main'):return self.recorrer(via=via,fin=fin)
    def ir(self,*pts):return self.recorrer(puntos=list(pts))
    def espera(self,pasos,persona=None):
        t=self.recorrer(espera=pasos,persona=persona)
        if persona:assert persona in t['cerca'],t
        return t
    def ramal(self):
        self.cerrar()
        antes=self.s()
        self.tecla('r')
        s=self.s()
        assert s['ramal']!=antes['ramal'] and s['revision']==antes['revision']+1
        assert s==self.js('game.read("auto").s')
        self.informe['acciones'].append({'caso':self.caso,'id':'mula','accion':s['historial'][-1]['accion'],
            'via':'R','dia':s['dia'],'minuto':round(s['minuto'],3),'revision':s['revision']})
    def copia(self,motivo):
        self.cerrar();self.tecla('h');self.elegir('Guardar copia manual');self.cerrar()
        copia=self.js('game.read("manual")')
        assert copia==self.js('game.w.data')
        self.tecla('h');self.elegir('Recuperar copia manual');self.cerrar()
        assert self.js('game.read("auto")')==copia==self.js('game.w.data')
        self.informe['copias'].append({'caso':self.caso,'motivo':motivo,'t':round(copia['t'],4),'grupos':len(copia['trail']),
            'vuelo':bool(copia['hilo'].get('vuelo')),'revision':copia['s']['revision'],'carga':copia['s']['sacos']})
    def elegir_accion(self,id,k,etiqueta=None,via='numero'):
        antes=self.resumen()
        self.abrir(id)
        self.leer(id+' · '+k,'#sheet p:not(.answer), #sheet button[data-n] span')
        if id=='ines' and not antes['abierto']:
            self.informe.setdefault('puesto_cerrado',[]).append(dict(self.panel(),caso=self.caso))
        porte='entero' if 'cargarS' in k else None
        self.accion(id,k,etiqueta=etiqueta,via=via,porte=porte,seguir=True)
        despues=self.resumen()
        if antes['dia']!=despues['dia']:
            self.informe['saltos'].append({'caso':self.caso,'causa':id+'.'+k,'desde':[antes['dia'],antes['minuto']],
            'hasta':[despues['dia'],despues['minuto']],'minutos':round(1440*(despues['dia']-antes['dia'])+despues['minuto']-antes['minuto'],3),
            'mensaje':self.panel()['mensaje']})
        if k=='pedirAyuda':
            etiqueta=next(x for x in self.informe['acciones'][-1]['opciones']if 'Pedir ayuda con la entrega' in x)
            if self.tomar_tiempo:
                assert antes['m']==despues['m'] and antes['p']==despues['p']
                assert 'traigan' not in etiqueta and 'Volver' not in etiqueta
            else:
                assert 'Que te traigan la mula' in etiqueta
            self.informe.setdefault('reuniones',[]).append({'opcion':etiqueta,'caso':self.caso,'antes':antes['m'],'despues':despues['m'],
                'distancia_m':round(math.dist(antes['m'],despues['m']),4)})
        self.leer('Respuesta a '+k,'#sheet .answer')
        if self.s()['escena']=='calle':self.cerrar()
    def importar(self,archivo):
        self.cerrar()
        d=leer(archivo)
        self.tecla('h')
        with self.p.expect_file_chooser(timeout=5000) as evento:self.elegir('Importar JSON')
        evento.value.set_files(archivo)
        self.p.wait_for_function('()=>!game.menu',timeout=5000)
        assert d==self.js('game.read("auto")')==self.js('game.w.data')
        self.informe.setdefault('archivosImportados',{})[archivo.name]=sha(archivo)
    def terminar(self,archivo):
        self.informe.update(errores=self.errores,capturasSHA={n:sha(D/n)for n in self.informe['capturas']})
        assert not self.errores,self.errores
        guardar(D/archivo,self.informe)
def aventura(q):
    q.espera(180);q.copia('Curva')
    huella=q.espera(300)
    assert huella['hilo']==12
    q.foto('01_La_curva')
    q.ramal();q.copia('Ramal tomado')
    a=q.elegir_accion
    a('grano','rastro')
    q.marcha(21);q.ramal()
    a('mula','cubierta')
    q.ir([27,-38.5]);a('ines','horno')
    a('escena','ocho');a('escena','volver')
    q.diario()
    q.ir(21);q.marcha(48);a('huellas','seguir')
    q.marcha(53.8);q.ir([54.5,-18.5]);a('martin','permiso',via='flechas')
    q.ir(53.8);q.marcha(158);a('corral','marca')
    q.marcha(183);a('cuenta','seis');a('cuenta','comparar')
    q.ir([-11.75,86.42]);a('domingo','molino');a('escena','aro')
    a('escena','volver');a('domingo','admitir')
    q.marcha(160);q.espera(2400,'lope');a('lope','acusar')
    q.diario()
    q.marcha(54);q.ir([56.5,-15.6]);a('yusuf','reparacion')
    q.ir(54);q.marcha(0);q.marcha(q.js('game.access.length-1.6'),'access')
    a('sancha','ayuda');q.copia('Al pie de la subida')
    for i,m in enumerate([6.4,12.3,20],1):
        q.marcha(m,'hill')
        if i==2:q.foto('02_Rebano')
        a('oveja'+str(i),'reunir')
    q.marcha(1.3,'hill');a('sancha','testigo')
    q.marcha(0,'access');q.marcha(53.8);q.ir([54.5,-18.5]);a('martin','confesion')
    q.ir([58.6,-18]);a('sol','trato')
    diario=q.diario('03_Decision')
    assert 'Lope escucha' in diario and 'Puedo ofrecer un viaje' in diario and 'callar' in diario
    q.copia('Antes de elegir')
    print('Pruebas reunidas',q.resumen(),flush=True)
    a('sol','pacto',via='clic')
    q.ir([54.5,-18.5],53.8)
    # Volver físicamente junto a la mula, allí donde se soltó el ramal.
    q.marcha(21)
    assert 'mula' in q.js('game.w.nearby()')
    q.ramal()
    a('descanso','pedirAyuda')
    assert q.s()['auxilio'] and 'callar' not in q.diario()
    for i in (1,2):
        q.marcha(158)
        a('corral','cargarS'+str(i))
        q.copia('Saco '+str(i)+' en la mula')
        if i==1:q.foto('04_Regreso')
        q.marcha(21);q.ir([27,-38.5])
        if i==2:q.foto('05_Ultima_entrega')
        a('ines','descargarS'+str(i))
        if i==1:
            q.copia('Primera entrega')
            assert q.s()['resolucion']=='abierta'
            q.ir(21)
    q.copia('Día siguiente')
    assert q.s()['resolucion']=='privada'
    q.foto('06_Alba')
    q.ir(21);q.marcha(53.8);q.ir([54.5,-18.5],[58.6,-18])
    a('sol','aceptar','Confirmar el turno del viaje pendiente')
    diario=q.diario('07_Compromiso')
    assert 'Debo a Sol un viaje.' in diario
    q.copia('Compromiso')
    resumen=q.resumen()
    assert (resumen['pan'],resumen['cola'],resumen['deuda']['elvira'])==(12,2,1)
    inf=q.informe
    suma=lambda k:sum(t[k]for t in inf['tramos'])
    pasos=sum(t['pasos']for t in inf['tramos']if t['via']!='espera')
    esperas=suma('pasos')-pasos
    lecturas=sum(t['pasos']for t in inf['lecturas'])
    cargas=sum(t['pasos']for t in inf['duracion_porte'])
    assert round(q.js('game.w.data.t')*60)==pasos+esperas
    inf['resultado']=resumen
    inf['reloj']={'marcha_s':pasos/60,'espera_s':esperas/60,'lectura_simulada_s':lecturas/60,'animacion_s':cargas/60,
       'total_s':(pasos+esperas+lecturas+cargas)/60,'distancia_m':round(suma('distancia'),3),'con_carga_m':round(suma('carga'),3),
       'descanso_o_elipsis_min_pueblo':sum(t['minutos']for t in inf['saltos'])}
    print('Reloj',inf['reloj'],flush=True)
    q.terminar('Aventura.json')
    from lecturas import resumen as contar
    contar(D/'Aventura.json')
def probar(html,modo):
    os.environ['MESA']='1';os.environ['LP_NUM_THREADS']='1'
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    with sync_playwright()as pw:
        b,p=abrir(pw,960,540,qs='?qa=1&inicio=1',game=html.resolve())
        q=Juego(p,D)
        try:
            q.inicializar(html,modo)
            if modo=='aventura':aventura(q)
            else:
                from recargas import verificar
                verificar(q)
        finally:b.close()
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('html',type=Path)
    ap.add_argument('--modo',choices=['aventura','recargas'],default='aventura')
    args=ap.parse_args()
    probar(args.html,args.modo)
