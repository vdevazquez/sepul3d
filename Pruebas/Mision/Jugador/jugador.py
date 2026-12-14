"""Auditoría del HTML empaquetado. Las decisiones se toman desde el teclado y el DOM."""
import argparse, hashlib, itertools, json, math, os, shutil, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
RAIZ=D.parents[2]
sys.path.insert(0,str(D.parents[1]))
from browser import abrir, sync_playwright
def leer(d):
    return json.loads(d.read_text(encoding='utf-8'))
def guardar(n,datos):
    (D/n).write_text(json.dumps(datos,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
catalogo=leer(RAIZ/'PrototipoWeb/mision.json')
anclas={}
for caso in leer(D.parent/'recorridos.json')['recorridos'].values():
    for a in caso['interacciones']:
        anclas[a['clave'].split('.')[0]]=[a['x'],a['y']]
anclas['mula']=[22.43,-42.43]
nombres={k:p['nombre'] for k,p in catalogo['personas'].items()}
nombres.update(corral='Corral',grano='Trigo',huellas='Huellas',cuenta='Cuenta',mula='Mula',
               oveja1='Oveja',oveja2='Oveja',oveja3='Oveja')
class Partida:
    def __init__(self,a,tmp):
        self.p=a
        self.tmp=tmp
        self.destino=tmp
        self.errores=[]
        self.p.on('pageerror',lambda e:self.errores.append(str(e)))
        self.informe={'acciones':[],'entradas':{},'observaciones':[],'capturas':[]}
        self.caso=''
    def js(self,*args):return self.p.evaluate(*args)
    def preparar(self):
        self.p.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=90000)
        self.js((D/'recorrer.js').read_text(encoding='utf-8'))
        self.tecla('h')
        for k in ['light','sound']:
            if self.p.locator('[data-id="'+k+'"]').is_checked():
                self.p.locator('[data-id="'+k+'"]').uncheck()
        self.p.locator('[data-id=scale]').evaluate("e=>{e.value='.45';e.dispatchEvent(new Event('change'))}")
        self.tecla('Escape')
        ajuste=self.js("""()=>{const gl=game.stage.renderer.getContext()
          return {sombras:game.opt.light,escala:game.opt.scale,sonido:game.opt.sound,modelos:game.totalModelos,filtro:game.stage.filtro?.activo,
            resolucion:[gl.drawingBufferWidth,gl.drawingBufferHeight],
            gpu:gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}
          }""")
        assert not ajuste['sombras'] and not ajuste['sonido']
        self.nueva_version='diaDevolucionTardia' in self.s()
        if self.nueva_version:assert ajuste.get('filtro')==True and ajuste['modelos']>=28
        self.informe['ajustes']=ajuste
        print(ajuste,flush=True)
    def tecla(self,k):
        self.p.keyboard.press(k)
        t=self.informe['entradas']
        t[k]=t.get(k,0)+1
    def panel(self):return self.js('panel()')
    def s(self):return self.js('game.w.data.s')
    def menu(self):return self.js('game.menu')
    def cerrar(self):
        if self.menu():self.tecla('Escape')
        assert not self.menu()
    def foto(self,n):
        if self.js("typeof game==='object'"):self.js('game.draw()')
        self.p.screenshot(path=str(self.destino/(n+'.jpg')),quality=93)
        self.informe['capturas'].append(n+'.jpg')
    def elegir(self,texto,via='numero'):
        panel=self.panel()
        candidatos=[i for i,q in enumerate(panel['opciones']) if texto in q]
        assert len(candidatos)==1,(self.caso,texto,panel)
        j=candidatos[0]
        boton=self.p.locator('#sheet:not([hidden]) button[data-n]').nth(j)
        assert boton.is_enabled() and boton.is_visible(),(texto,panel)
        if via=='clic':
            boton.click(timeout=10000)
            self.informe['entradas']['clic']=self.informe['entradas'].get('clic',0)+1
        elif via=='flechas':
            self.tecla('ArrowDown')
            for _ in range(j):self.tecla('ArrowDown')
            assert boton.evaluate('b=>document.activeElement===b'),panel
            self.tecla('Enter')
        else:
            assert j<9
            self.tecla(str(j+1))
        return panel
    def nueva(self,nombre):
        self.cerrar()
        self.caso=nombre
        self.tecla('h')
        self.elegir('Nueva partida')
        self.elegir('Empezar de nuevo')
        assert self.s()['revision']==0 and self.js('game.w.data.lab')
    def ir(self,id):
        cerca=self.js('p=>acercar(p)',anclas[id])
        assert id in cerca,(self.caso,id,cerca)
    def abrir(self,id,acercar=False,tecla='e'):
        if id=='escena':
            assert self.s()['escena']!='calle' and self.menu()=='talk'
            return
        self.cerrar()
        if id=='descanso':
            self.tecla('t')
        else:
            if acercar:self.ir(id)
            cerca=self.js('game.w.nearby()')
            assert id in cerca,(id,cerca,self.js('game.w.data.p'))
            self.tecla(tecla)
            if self.menu() in ('pick','gate'):
                self.elegir(nombres[id])
                self.informe['entradas']['selector_contexto']=self.informe['entradas'].get('selector_contexto',0)+1
        assert self.menu()=='talk',(id,self.panel())
    def accion(self,id,k,etiqueta=None,via='numero',porte=None,seguir=False):
        texto=etiqueta or catalogo['acciones'][k]['etiqueta']
        antes=self.s()
        panel=self.elegir(texto,via)
        if porte:
            assert self.js('!!game.stage.porte')
            assert self.s()==antes
            if porte=='cancelar':
                self.js('()=>{for(let i=0;i<20;i++) game.tick(1/60,{})}')
                self.tecla('Escape')
                assert self.s()==antes and not self.js('!!game.stage.porte')
                assert self.js('game.read("auto").s')==antes
                return
            if porte=='completar':self.tecla('e')
            if porte=='entero':
                pasos=self.js('()=>{let n=0;while(game.stage.porte&&n<3600){game.tick(1/60,{});n++}return n}')
                assert 0<pasos<3600
                self.informe.setdefault('duracion_porte',[]).append({'accion':k,'pasos':pasos})
            assert not self.js('!!game.stage.porte')
        s=self.s()
        assert s['revision']==antes['revision']+1,(id,k,self.panel(),s['historial'][-1:])
        assert s['historial'][-1]['accion']==k and s['historial'][-1]['id']==id
        assert self.js('game.read("auto").s')==s
        self.informe['acciones'].append({'caso':self.caso,'id':id,'accion':k,'via':via,
            'titulo':panel['titulo'],'opciones':panel['opciones'],'dia':s['dia'],'minuto':round(s['minuto'],3),
            'revision':s['revision']})
        if not seguir:self.cerrar()
        return s
    def hacer(self,id,k,acercar=False,**kw):
        self.abrir(id,acercar)
        return self.accion(id,k,**kw)
    def caminar(self,**kw):
        self.cerrar()
        t=self.js('q=>andar(q)',kw)
        assert t['error']<.8 and t['maximo_paso_m']<.09,t
        assert t['mensaje']=='Fin del recorrido.',t
        self.informe.setdefault('tramos',[]).append({'caso':self.caso,**t})
    def esperar(self,m):
        self.cerrar()
        x=self.js('m=>hastaMinuto(m)',m)
        assert abs(x['minuto']-m)<.01,(x,m)
        self.informe.setdefault('esperas',[]).append({'caso':self.caso,**x})
        return x
    def resumen(self):
        return self.js("""()=>{const {s,p,m}=game.w.data,{pan,cola,abierto,oferta,horario,carga}=game.w.state
         return {dia:s.dia,minuto:s.minuto,resolucion:s.resolucion,trabajo:s.trabajo,adelanto:s.adelanto,
                 deuda:s.deuda,sacos:s.sacos,pan,cola,abierto,oferta,horario,carga,p,m,ramal:s.ramal}}""")
    def tardia(self):
        self.nueva('Porte tardío')
        self.hacer('descanso','callar',via='flechas')
        assert self.s()['dia']==2 and self.s()['resolucion']=='silencio'
        self.caminar(hasta=53.8)
        self.caminar(xy=[54.5,-18.5])
        self.abrir('martin')
        self.accion('martin','reparar',via='clic')
        self.caminar(retorno=53.8)
        self.caminar(hasta=158)
        self.hacer('descanso','pedirAyuda')
        self.js('game.draw()')
        self.abrir('corral')
        self.informe['menu_porte']=self.panel()
        self.foto('01_Corral')
        self.accion('corral','cargarS2',porte='cancelar')
        self.hacer('corral','cargarS2',porte='completar')
        self.hacer('corral','cargarS1',porte='entero')
        assert self.s()['sacos']=={'S1':'mula','S2':'mula'}
        self.caminar(hasta=21)
        self.caminar(xy=[27,-38.5])
        antes=self.resumen()
        assert antes['abierto'] and antes['carga']==2
        self.esperar(1440+660.02)
        self.abrir('ines')
        self.informe['menu_cerrado']=self.panel()
        assert not any('lea la cuenta' in s for s in self.panel()['opciones'])
        self.foto('02_Puesto_cerrado')
        self.accion('ines','descargarS2',porte='entero')
        self.hacer('ines','descargarS1',porte='completar')
        cierre=self.resumen()
        assert cierre['sacos']=={'S1':'horno','S2':'horno'}
        assert cierre['adelanto']=='cancelado' and cierre['resolucion']=='silencio'
        assert cierre['deuda']['elvira']==1 and cierre['dia']==2 and not cierre['abierto']
        self.hacer('descanso','amanecer',etiqueta='Descansar hasta las nueve de la mañana')
        alba=self.resumen()
        assert alba['dia']==3 and alba['resolucion']=='silencio' and alba['deuda']['elvira']==1
        self.abrir('ines')
        self.informe['menu_alba_tardia']=self.panel()
        if self.nueva_version:
            assert self.s()['diaDevolucionTardia']==2
            assert 'Me quedan ocho hogazas' in self.panel()['detalle']
            assert (alba['pan'],alba['cola'],alba['horario'])==(8,4,'07:30–14:00')
        self.foto('03_Alba_tardia')
        modelos=self.js('''()=>{
            const a=game.stage.nodes
            return {hogazas:a.puesto.children.filter(n=>n.visible&&n.name.startsWith("Hogaza")).length,
               cola:Object.entries(a).filter(([id,o])=>id.startsWith('fila')&&o.visible).length}
        }''')
        assert (modelos['hogazas'],modelos['cola'])==(alba['pan'],alba['cola']),modelos
        self.informe['modelos_alba']=modelos
        self.cerrar()
        self.tecla('j')
        self.informe['cuaderno_tardio']=self.panel()
        self.cerrar()
        self.informe['porte_tardio']={'llegada':antes,'cierre':cierre,'alba':alba}
        print('Porte tardío',self.informe['porte_tardio'],flush=True)
    def importar(self,ruta,correcta=True):
        self.cerrar()
        self.tecla('h')
        with self.p.expect_file_chooser(timeout=15000) as elegir:
            self.elegir('Importar JSON',via='clic')
        elegir.value.set_files(str(ruta))
        if correcta:
            self.p.wait_for_function('()=>!game.menu',timeout=20000)
            estado=self.js('game.w.data')
            assert estado==self.js('game.read("auto")')
            return estado
        self.p.wait_for_function("()=>document.querySelector('#message').textContent.includes('No se pudo leer')",timeout=10000)
        assert self.menu()=='settings'
        self.cerrar()
    def legados(self):
        self.caso='Compatibilidad'
        info=[]
        espera=['lope','sol','lope','ines','corral','ines','ines','ines','ines']
        for ruta,id in zip(sorted((D/'Legado').glob('*.json')),espera,strict=True):
            orig=leer(ruta)
            assert 'plano' not in orig and 'diaDevolucionTardia' not in orig['s']
            estado=self.importar(ruta)
            assert estado['s']==orig['s']
            if self.nueva_version:assert estado['plano']==2
            self.abrir(id)
            info.append({'archivo':ruta.name,'sha256':sha(ruta),'relato_igual':True,
               'ajuste_posicion':estado['p']!=orig['p'] or estado['m']!=orig['m'],'plano':estado.get('plano'),
               'menu':self.panel()['titulo'],'opciones':self.panel()['opciones']})
            self.cerrar()
        self.informe['legado']=info
        print(len(info),'archivos anteriores abiertos',flush=True)
    def copias(self):
        self.cerrar()
        self.caso='Persistencia'
        datos=self.js('game.w.data')
        self.tecla('h')
        self.elegir('Guardar copia manual','clic')
        assert self.js('game.read("manual")')==datos
        self.informe['recuperar_inmediato']=any('Recuperar copia manual' in s for s in self.panel()['opciones'])
        with self.p.expect_download(timeout=15000) as descarga:
            self.elegir('Exportar JSON',via='clic')
        exportada=self.tmp/'exportada.json'
        descarga.value.save_as(str(exportada))
        assert leer(exportada)==datos
        self.nueva('Copia de respaldo')
        self.tecla('h')
        self.elegir('Recuperar copia manual',via='clic')
        assert self.js('game.w.data')==datos
        self.nueva('Restauración de archivo')
        assert self.importar(exportada)==datos
        incoherente=leer(exportada)
        incoherente['s']['sacos']['S1']='inexistente'
        archivo=self.tmp/'invalida.json'
        archivo.write_text(json.dumps(incoherente))
        self.importar(archivo,False)
        assert self.js('game.w.data')==datos and self.js('game.read("auto")')==datos
        if self.nueva_version:
            anterior=leer(exportada)
            del anterior['s']['diaDevolucionTardia']
            anterior.pop('plano',None)
            archivo=self.tmp/'antigua_sin_fecha.json'
            archivo.write_text(json.dumps(anterior))
            sin_fecha=self.importar(archivo)
            assert sin_fecha['s']==anterior['s']
            self.tecla('j')
            self.informe['anterior_sin_fecha']=self.panel()
            assert 'Falta la fecha de devolución' in self.panel()['detalle']
            self.cerrar()
            assert self.resumen()['pan']==3 and self.resumen()['cola']==7
            assert self.importar(exportada)==datos
        self.informe['guardado']={'manual':True,'exportado':sha(exportada),'restaurado':True,
            'invalida_rechazada_sin_mutacion':True,'estado':self.resumen()}
        print('Manual, exportación, restauración y archivo inválido',flush=True)
    def recargar(self):
        self.cerrar()
        original=self.js('game.read("auto")')
        assert original['s']['resolucion']=='silencio' and original['s']['reparacionTardia']
        url=self.p.url.split('?')[0]
        self.p.goto(url,timeout=90000)
        pasos=[]
        for i in [0,1]:
            if i:self.p.reload(timeout=90000)
            self.p.locator('#load').wait_for(state='hidden',timeout=90000)
            assert self.js("typeof window.game==='undefined'")
            self.tecla('j')
            libro=self.p.locator('#sheet').inner_text()
            assert 'Saco 1 · horno' in libro and 'Saco 2 · horno' in libro and 'Debo a Sol un viaje.' in libro
            if self.nueva_version:assert 'alivió la cola' in libro
            self.tecla('Escape')
            self.tecla('e')
            if '¿Qué buscas?' in self.p.locator('#sheet').inner_text():
                self.p.locator('#sheet button').filter(has_text='Inés').first.click()
            puesto=self.p.locator('#sheet').inner_text()
            assert ('8 hogazas · 4 en la fila' if self.nueva_version else '3 hogazas · 7 en la fila') in puesto
            auto=self.js('JSON.parse(localStorage.getItem("sepulveda.v2.auto"))')
            for k,v in original['s'].items():
                if k!='minuto':assert auto['s'][k]==v,k
            pasos.append({'ciclo':i+1,'cuaderno':libro,'puesto':puesto,
               'momento_guardado':auto['s']['minuto'],'coincide_relato_salvo_reloj':True})
        self.informe['arranque_normal']=pasos
        print('Dos arranques normales con autoguardado vigente',flush=True)
    def claves(self):
        self.nueva('Controles')
        self.hacer('descanso','recuperar',etiqueta='Pedir que te traigan la mula')
        self.hacer('mula','soltar')
        inicial=self.js('game.w.data.p')
        self.p.keyboard.down('w')
        self.js('()=>{for(let i=0;i<34;i++)game.tick(1/60,game.input(1/60))}')
        self.p.keyboard.up('w')
        recorrido=math.dist(self.js('game.w.data.p'),inicial)
        assert recorrido>.4
        self.tecla('m')
        self.elegir('Hacia Azogue y museo')
        assert self.js('!!game.w.follow')
        self.tecla('Escape')
        assert not self.js('game.w.follow')
        self.tecla('v')
        assert self.js('game.opt.eye')
        self.tecla('v')
        self.tecla('u')
        self.js('game.hud(true)')
        assert self.p.locator('#hud').is_hidden()
        self.tecla('u')
        self.tecla('h')
        self.elegir('Controles y reasignación',via='clic')
        self.elegir('Interactuar · E',via='clic')
        self.tecla('f')
        assert self.js('game.opt.keys.use')=='KeyF'
        self.cerrar()
        self.ir('grano')
        self.tecla('e')
        assert not self.menu()
        self.abrir('grano',tecla='f')
        self.accion('grano','rastro',via='flechas')
        self.tecla('h')
        self.elegir('Controles y reasignación')
        self.elegir('Restablecer teclas',via='clic')
        assert self.js('game.opt.keys.use')=='KeyE'
        self.cerrar()
        self.tecla('h')
        self.p.locator('[data-id=size]').focus()
        self.tecla('End')
        assert self.js('game.opt.size')==1.5
        self.cerrar()
        self.abrir('ines',True)
        self.tecla('ArrowUp')
        self.tecla('ArrowUp')
        assert self.js("document.activeElement.textContent.includes('Seguir andando')")
        visible=self.js("""()=>{const r=document.activeElement.getBoundingClientRect(),s=document.querySelector('#sheet').getBoundingClientRect()
                 return r.bottom<=s.bottom+1&&r.top>=s.top-1}""")
        assert visible
        self.foto('04_Texto_ampliado')
        self.tecla('Enter')
        assert not self.menu()
        self.tecla('h')
        self.p.locator('[data-id=size]').evaluate("e=>{e.value='1';e.dispatchEvent(new Event('change'))}")
        self.cerrar()
        self.hacer('huellas','seguir',True)
        self.hacer('descanso','recuperar',etiqueta='Pedir que te traigan la mula')
        self.tecla('r')
        assert not self.s()['ramal']
        self.abrir('mula')
        self.accion('mula','cubierta')
        self.hacer('mula','tomar')
        self.tecla('r')
        assert not self.s()['ramal']
        self.tecla('r')
        assert self.s()['ramal']
        self.informe['teclas']={'w_m':round(recorrido,4),'reasignacion':'E→F→E',
            'mapa_y_cancelacion':True,'texto_150_ultimo_boton_en_pantalla':visible,'ramal_R':True}
        print('Controles y texto ampliado',flush=True)
    def agenda(self):
        self.nueva('Agenda y rumor')
        self.hacer('corral','intrusion',True)
        assert 'lope' in self.s()['testigos']
        self.esperar(555.02)
        assert not self.s()['recuerdos'].get('domingo')
        self.esperar(569.1)
        assert self.s()['recuerdos']['domingo']['origen']=='lope'
        self.abrir('domingo',True)
        assert 'Lope me contó' in self.panel()['detalle']
        self.informe['rumor']=self.panel()
        self.foto('05_Rumor')
        self.cerrar()
        self.esperar(576.05)
        self.hacer('descanso','noche')
        assert not self.js('game.w.state.activos')
        for k in ['lope','domingo','sol','martin','sancha','yusuf']:
            assert k not in self.js('p=>acercar(p)',anclas[k])
        self.abrir('ines',True)
        assert self.panel()['titulo']=='Puesto de Inés' and len(self.panel()['opciones'])==2
        self.accion('ines','ocho')
        self.hacer('cuenta','molino',True,seguir=True)
        self.hacer('escena','seis',seguir=True)
        self.hacer('escena','aro',seguir=True)
        self.hacer('escena','volver')
        self.hacer('cuenta','comparar',True)
        for minuto in [359.98,360.02,420.02,450.02,480.02]:
            estado=self.esperar(1440+minuto)
            esperados=sorted(k for k,v in catalogo['personas'].items() if v['inicio']<=minuto<v['fin'])
            assert sorted(estado['activos'])==esperados
        self.abrir('ines',True)
        assert 'candil' in self.panel()['detalle']
        self.cerrar()
        self.hacer('domingo','admitir',True)
        self.hacer('yusuf','reparacion',True)
        self.hacer('lope','acusar',True)
        self.abrir('lope',True)
        assert not any('Hacer pública' in texto for texto in self.panel()['opciones'])
        self.accion('lope','callar')
        assert self.s()['resolucion']=='silencio'
        print('Turnos, memoria, relato y falsa acusación',flush=True)
    def privada(self):
        self.nueva('Pacto antes del cotejo')
        self.hacer('sol','trato',True)
        self.abrir('sol',True)
        assert not any('Firmar' in texto for texto in self.panel()['opciones'])
        self.cerrar()
        self.hacer('ines','horno',True,seguir=True)
        self.hacer('escena','ocho',seguir=True)
        self.hacer('escena','volver')
        self.hacer('martin','permiso',True)
        self.hacer('corral','marca',True)
        self.hacer('martin','confesion',True)
        self.hacer('sol','pacto',True)
        assert not self.s()['hechos']['Seis'] and not self.s()['hechos']['Testigo']
        self.abrir('descanso')
        assert not any('Callar' in texto for texto in self.panel()['opciones'])
        self.cerrar()
        self.tecla('h')
        self.p.locator('[data-id=porte]').uncheck()
        self.cerrar()
        self.ir('corral')
        self.hacer('descanso','pedirAyuda')
        self.hacer('corral','cargarS2')
        self.hacer('corral','cargarS1')
        self.tecla('r')
        assert not self.s()['ramal']
        animal=self.js('game.w.data.m')
        self.ir('ines')
        self.hacer('descanso','recuperar',etiqueta='Volver junto a la mula cargada')
        assert animal==self.js('game.w.data.m')
        assert math.dist(animal,self.js('game.w.data.p'))<2.1
        self.caminar(hasta=21)
        self.caminar(xy=[27,-38.5])
        self.hacer('ines','descargarS2')
        self.hacer('ines','descargarS1')
        assert self.s()['resolucion']=='privada'
        self.hacer('sol','aceptar',True,etiqueta='Confirmar el turno del viaje pendiente')
        self.abrir('sol',True)
        assert not any('Confirmar el turno' in texto for texto in self.panel()['opciones'])
        self.cerrar()
        assert self.s()['deuda']['elvira']==1
        self.informe['privada']=self.resumen()
        self.tecla('h')
        self.p.locator('[data-id=porte]').check()
        self.cerrar()
        print('Pacto, recua y encargo',flush=True)
    def ordenes(self):
        serie=[]
        ovejas=list(itertools.permutations(('oveja1','oveja2','oveja3')))
        for i,orden in enumerate(itertools.permutations(('Ocho','Seis','MarcaCorral','Testigo'))):
            self.nueva('Orden %02d'%(i+1))
            for visita in orden:
                self.abrir('lope',True)
                assert not any('Hacer pública' in o for o in self.panel()['opciones'])
                self.cerrar()
                if visita=='Ocho':self.hacer('ines','ocho' if i%2 else 'leerOcho',True)
                if visita=='Seis':
                    if i%4<2:self.hacer('domingo','leerSeis',True)
                    else:self.hacer('cuenta','seis',True)
                if visita=='MarcaCorral':
                    if i%2:self.hacer('martin','permiso',True)
                    else:self.hacer('corral','intrusion',True)
                    self.hacer('corral','marca',True)
                if visita=='Testigo':
                    if i%4<2:self.hacer('sancha','ayuda',True)
                    for oveja in ovejas[i%6]:self.hacer(oveja,'reunir',True)
                    self.hacer('sancha','testigo',True)
                assert self.s()['hechos'][visita]
            self.abrir('lope',True)
            if i==0:self.foto('06_Queja')
            final=self.accion('lope','queja')
            assert final['resolucion']=='publica' and not final['hechos']['Confesion']
            assert final['sacos']=={'S1':'horno','S2':'horno'}
            assert self.js('game.w.state.pan')==14
            serie.append({'orden':orden,'ovejas':final['ovejas'],'lecturas':final['leidasPor'],
               'permiso':final['permiso'],'intrusion':final['intrusion'],'resultado':final['resolucion']})
            if (i+1)%6==0:print(i+1,'órdenes de pruebas',flush=True)
        self.hacer('ines','aceptar',True,etiqueta='Aceptar el porte y cobrar el adelanto',via='flechas')
        assert self.s()['adelanto']=='cobrado'
        self.abrir('ines',True)
        assert not any('cobrar' in o for o in self.panel()['opciones'])
        self.cerrar()
        self.informe['permutaciones']=serie
        self.informe['publica']=self.resumen()
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--juego',type=Path,default=RAIZ/'PrototipoWeb'/'Jugar.html')
    parser.add_argument('--guardar',action='store_true')
    parser.add_argument('--casos',default='legados,claves,agenda,privada,ordenes,tardia,copias,recargar')
    opcion=parser.parse_args()
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,sorted(os.sched_getaffinity(0))[:2])
    os.environ.setdefault('MESA','1')
    os.environ.setdefault('LP_NUM_THREADS','2')
    with tempfile.TemporaryDirectory(prefix='sepulveda_jugador_') as t,sync_playwright() as pw:
        tmp=Path(t)
        juego=tmp/'Jugar.html'
        shutil.copyfile(opcion.juego,juego)
        b,a=abrir(pw,width=860,height=520,game=juego)
        try:
            q=Partida(a,tmp)
            q.informe.update(sha256_juego=sha(juego),navegador=b.version,vista=a.viewport_size,mesa=os.getenv('MESA'),
                guiones={p.name:sha(p) for p in (Path(__file__),D/'recorrer.js',D.parents[1]/'browser.py')})
            q.preparar()
            for nombre in opcion.casos.split(','):
                assert nombre in ['legados','claves','agenda','privada','ordenes','tardia','copias','recargar']
                getattr(q,nombre)()
            assert not q.errores,q.errores
            q.informe['errores']=q.errores
            hechas=sorted({x['accion'] for x in q.informe['acciones']})
            q.informe['acciones_distintas']=hechas
            if len(opcion.casos.split(','))==8:
                assert hechas==sorted(catalogo['acciones']),set(catalogo['acciones'])-set(hechas)
            print(len(hechas),'acciones distintas',len(q.informe['acciones']),'elecciones de misión',flush=True)
            if opcion.guardar:
                destino=D if q.nueva_version else D/'F'
                destino.mkdir(exist_ok=True)
                for nombre in q.informe['capturas']:shutil.copyfile(tmp/nombre,destino/nombre)
                guardar(destino.relative_to(D)/'Resultados.json',q.informe)
        finally:
            b.close()
if __name__=='__main__':main()
