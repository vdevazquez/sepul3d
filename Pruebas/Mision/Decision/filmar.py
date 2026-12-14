"""Capturar una sola partida con el HTML, el guion y el JSON de la pasada de control."""
import sys
sys.dont_write_bytecode=True
import base64,hashlib,json,subprocess,time
from pathlib import Path
from collections import Counter
from control import D,Control,guardar,opciones,limitar,sync_playwright,BASE,sha,firma
from toma import HZ,TROZO,orden
from comprobar import analizar
import intervalo

class Pausa(Exception):pass

def leer(f):
    return json.loads(f.read_text(encoding='utf8'))

def resumen_mp4(toma,mp4):
    c=toma.config
    carpeta=toma.raiz
    # Un solo flujo de JPEG provenientes de Chromium y una sola mezcla del principio al fin.
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-filter_threads','1',
         '-framerate',str(toma.fps),'-start_number','0','-i','Cuadros/f%06d.jpg',
         '-f','f32le','-ar',str(HZ),'-ac','2','-i','mezcla.f32le',
         '-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','medium','-crf','17','-threads','1',
         '-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-c:a','aac','-b:a','160k','-movflags','+faststart','-y','Codificacion.mp4']
    subprocess.run(cmd,check=True,cwd=carpeta)
    tmp=carpeta/cmd[-1]
    eventos=[dict(nombre=e['nombre'],cuadro=e['cuadro']-toma.primero,revision=e['revision'],estado=e['estado'])
            for e in toma.d['eventos'] if toma.primero<=e['cuadro']<toma.fin]
    prueba=analizar(tmp,c['ancho'],c['alto'],toma.fps,toma.total,eventos)
    sonido=prueba['sonido']
    assert not sonido['silencios_68dB_30ms'] and sonido['pico_dBTP']<=0,sonido
    for a,b in zip(toma.audio['rms_por_canal'],sonido['rms_estereo'],strict=True):assert .75<a/b<1.25
    tmp.replace(mp4)
    ficha={**c,'juego':c['html'],'mp4':mp4.name,'sha256':sha(mp4),'bytes':mp4.stat().st_size,
        'ffmpeg':orden(['ffmpeg','-version']).splitlines()[0],'codificacion':cmd,
        'cuadros':toma.total,'pasos':toma.total*toma.cada,'duracion_s':toma.total/toma.fps,
        'cuadros_distintos':len(toma.distintos),'sha256_jpeg_concatenados':toma.huella.hexdigest(),
        'bytes_jpeg':toma.bytes,'audio':toma.audio,'analisis':prueba,
        'registro':sha(toma.salida),'reanudaciones':toma.reanudaciones,
        'eventos':eventos,
        'recarga_real_al_terminar':toma.d['recargas'][-1],
        'metodo':'Chromium local a paso fijo. Se pulsa cada opción en el HTML. Una imagen de pantalla por cuadro y una mezcla de Web Audio. La marcha de pacto es asistida. El guion de silencio usa teclado y ratón después de la preparación. La partida recarga mediante Ajustes. El reinicio de Chromium se prueba aparte. La cadencia elegida para el vídeo no mide rendimiento.'}
    guardar(mp4.with_suffix('.json'),ficha)
    print(mp4,ficha['bytes'],'bytes',ficha['duracion_s'],'s',ficha['cuadros_distintos'],'JPEG distintos',sonido,flush=True)

class Toma(Control):
    def __init__(self,pw,op):
        self.plan=leer(op.plan)
        op.beltran=self.plan.get('beltran',False)
        assert self.plan['apta'] and len(self.plan['recargas'])>=2,'Hace falta el ensayo --reiniciar.'
        assert not op.reiniciar and not op.fuera and not op.fotos,'Estas opciones son de control.py.'
        if op.solo_audio:assert not (op.piloto or op.reanudar or op.limite)
        assert op.via==self.plan['ruta'] and op.fps==self.plan['fps_salida']
        assert op.destino.resolve()!=op.plan.resolve().parent
        if op.reanudar:assert (op.destino/'Configuracion.json').is_file()
        elif op.destino.exists():assert not any(op.destino.iterdir()),'Usa una carpeta nueva o --reanudar.'
        super().__init__(pw,op)
        self.nombre,self.primero,self.fin=intervalo.elegir(self.plan,op)
        self.mp4=self.raiz/(self.nombre+'.mp4')
        assert not self.mp4.exists(),'La película ya está terminada.'
        self.carpeta=self.raiz/'Cuadros'
        self.carpeta.mkdir(exist_ok=op.reanudar)
        self.progreso=self.raiz/'Avance.json'
        self.testigo=self.raiz/'Pausa.json'
        self.pendiente=None
        self.reanudaciones=[]
        self.total=self.fin-self.primero
        self.config={**self.base,'piloto':bool(op.piloto),'tramo':op.tramo,'solo_audio':op.solo_audio,'primero':self.primero,'fin_exclusivo':self.fin,
            'plan':sha(op.plan),'navegador':self.b.version,'ajustes':self.plan['ajustes'],
            'captura':{f.name:sha(f) for f in [D/'filmar.py',D/'intervalo.py',D/'visor.js',D/'comprobar.py',BASE/'toma.py',BASE/'AudioToma.js']}}
        for k,v in self.base.items():
            if k!='recarga_intermedia':assert self.plan[k]==v,(k,self.plan[k],v)
        assert self.b.version==self.plan['navegador']
        f=self.raiz/'Configuracion.json'
        if op.reanudar:
            assert leer(f)==self.config,'Ha cambiado alguna fuente, el guion, la resolución o el navegador.'
            if self.progreso.exists():self.reanudaciones=leer(self.progreso)['reanudaciones']
        else:guardar(f,self.config)
        self.huella=hashlib.sha256()
        self.distintos=set()
        self.bytes=0
        cuadros=sorted(self.carpeta.glob('*.jpg'))
        self.hechos=len(cuadros)
        assert self.hechos<=self.total
        for i,g in enumerate(cuadros):
            assert g==self.fichero(i)
            datos=g.read_bytes()
            assert g.with_suffix('.sha256').read_text()==hashlib.sha256(datos).hexdigest()
            self.anotar(datos)
        self.solape=min(8,self.hechos)
        self.desde=max(0,self.primero+self.hechos-8)
        if op.solo_audio:self.desde=self.fin
        self.validos=0
        self.nuevos=0
        self.segundos={'calle':0.,'panel':0.}
        self.conteo=Counter()
        self.audio=None
        self.toma_iniciada=None
        if op.reanudar:
            self.reanudaciones.append(dict(previos=self.hechos,solape=self.solape,coinciden=[]))
            if self.testigo.is_file():
                pausa=leer(self.testigo)
                if pausa['cuadro']==self.primero+self.hechos:self.pendiente=pausa
        self.guardar_avance()
        print('Grabación',self.primero,'a',self.fin-1,'ya presentes',self.hechos,'en',self.raiz,flush=True)

    def guardar_avance(self):
        guardar(self.progreso,dict(cuadros=self.hechos+self.nuevos,total=self.total,
            acumulados_s=(self.hechos+self.nuevos)/self.fps,segundos_proceso=round(time.monotonic()-self.t0,3),
            segundos_capturando=self.segundos,cuadros_nuevos=dict(self.conteo),bytes_jpeg=self.bytes,
            sha256_jpeg_concatenados=self.huella.hexdigest(),reanudaciones=self.reanudaciones))

    def fichero(self,i):
        return self.carpeta/f'f{i:06}.jpg'

    def certificar(self):
        # Estado tras el último paso del grupo, justo antes de cualquier entrada
        # del siguiente. Incluye el generador del sonido y el historial completo.
        estado=self.js("""()=>({partida:game.w.data,menu:game.menu,reloj:tiempoAudio,
            lente:game.stage.cam.matrixWorld.toArray(),vista:game.stage.view,
            figuras:['elvira','mula','ines','fila0'].map(id=>{
                const o=game.stage.nodes[id]
                return o.visible?[o.position.toArray(),o.quaternion.toArray()]:null
            }),
            porte:game.stage.porte?game.stage.pasoPorte:null,contadores:toma.adios(),
            audio:[game.audio.seed,game.audio.seq,game.audio.cascos,game.audio.lastBell,game.audio.theme],
            sonidos:sucesosAudio})""")
        assert estado['contadores']['n']==self.n*self.cada
        assert abs(estado['reloj']-self.n/self.fps)<1e-7
        return dict(cuadro=self.n,revision=estado['partida']['s']['revision'],pasos=self.n*self.cada,
                    avisos=len(estado['sonidos']),estado=firma(estado),entradas=firma(self.d['entradas']))

    def anotar(self,datos):
        assert datos[:2]==b'\xff\xd8' and datos[-2:]==b'\xff\xd9'
        self.huella.update(datos)
        self.distintos.add(hashlib.sha256(datos).digest())
        self.bytes+=len(datos)

    def empezar(self):
        super().empezar()
        for k in ('ajustes','previa'):assert self.plan[k]==self.d[k],k
        self.js('game.audio.enabled=true')
        self.js((BASE/'AudioToma.js').read_text(encoding='utf8'),dict(segundos=self.fin/self.fps+.2,hz=HZ))
        self.js((D/'visor.js').read_text(encoding='utf8'))

    def grabar(self):
        i=self.n-self.primero
        t=time.monotonic()
        pausa=self.js('cada=>pintarToma({cada})',self.cada)
        if i<0:return
        jpg=self.jpeg()
        f=self.fichero(i)
        if i<self.hechos:
            igual=jpg==f.read_bytes()
            self.reanudaciones[-1]['coinciden'].append(igual)
            if i>=self.hechos-5:
                assert igual,('La continuidad de imagen ha fallado',i)
                self.validos+=1
            return
        assert self.pendiente is None
        assert self.validos==min(self.solape,5) and i==self.hechos+self.nuevos
        assert not f.exists()
        f.with_suffix('.sha256').write_text(hashlib.sha256(jpg).hexdigest())
        # Cuando dos lecturas del menú coinciden byte a byte pueden
        # compartir espacio en disco. La captura se efectúa en cada paso.
        if pausa and i>0 and self.fichero(i-1).read_bytes()==jpg:
            try:f.hardlink_to(self.fichero(i-1))
            except FileExistsError:raise
            except OSError:pass
        if not f.exists():
            tjpg=f.with_suffix('.parcial')
            tjpg.write_bytes(jpg)
            tjpg.replace(f)
        self.anotar(jpg)
        self.nuevos+=1
        grupo='panel' if pausa else 'calle'
        self.segundos[grupo]+=time.monotonic()-t
        self.conteo[grupo]+=1
        if not self.toma_iniciada:self.toma_iniciada=t
        if self.nuevos==1 or self.nuevos%(self.fps*2)==0:
            self.guardar_avance()
            print('Imagen',i+1,'de',self.total,'·',round(time.monotonic()-self.toma_iniciada,2),'s de captura',flush=True)
        assert not self.d['errores'],self.d['errores']

    def avanzar(self,n,fin=None):
        if self.previos:return super().avanzar(n,fin)
        while n>0:
            if self.n>=self.fin:return super().avanzar(n,fin)
            if self.n<self.desde:
                k=min(self.desde-self.n,4*self.fps,n)
                hechos,activo=self.js('x=>repetirToma(x)',dict(fotogramas=k,cada=self.cada,fin=fin))
            else:
                self.grabar()
                hechos,activo=self.js('x=>toma.avanzar(x)',dict(fotogramas=1,cada=self.cada,fin=fin))
                assert hechos==1
            n-=hechos
            self.n+=hechos
            if self.pendiente and self.n==self.pendiente['cuadro']:
                assert self.certificar()==self.pendiente,'Cambió el estado de la misión, los controles o la mezcla.'
                self.reanudaciones[-1]['continuidad']=self.pendiente
                self.pendiente=None
            if self.n==self.fin:self.mezclar()
            elif self.op.limite and self.nuevos>=self.op.limite:raise Pausa
            if fin and not activo:return
        assert not fin,('Tiempo agotado',fin,self.leer())

    def mezclar(self):
        import numpy as np
        self.guardar_avance()
        assert self.hechos+self.nuevos==(0 if self.op.solo_audio else self.total)
        assert self.validos==min(5,self.hechos)
        assert self.audio is None
        inicio=self.primero*HZ//self.fps
        final=self.fin*HZ//self.fps
        muestras=final-inicio
        assert muestras==self.total*HZ//self.fps
        print('Mezcla',muestras,'muestras por canal',flush=True)
        informe=self.js('n=>mezclarToma(n)',final)
        assert abs(informe['tiempoAudio']-self.fin/self.fps)<1e-6
        sucesos=self.js('sucesosAudio')
        self.js('game.audio.enabled=false')
        instantes=[]
        for e in sucesos:
            muestra=e['paso']*HZ//60
            if inicio<=muestra<final:instantes.append(dict(muestra=muestra-inicio,**e))
        guardar(self.raiz/'Sonidos.json',instantes)
        energia=np.zeros(2)
        pico=0
        trozos=0
        destino=self.raiz/'mezcla.f32le'
        with destino.open('wb') as f:
            for i in range(inicio,final,8*TROZO):
                tramos=[[j,min(TROZO,final-j)] for j in range(i,min(final,i+8*TROZO),TROZO)]
                for buf,(_,m) in zip(self.js('xs=>xs.map(trozoToma)',tramos),tramos,strict=True):
                    bruto=base64.b64decode(buf,validate=True)
                    assert len(bruto)==8*m
                    f.write(bruto)
                    y=np.frombuffer(bruto,dtype='<f4').reshape(-1,2)
                    energia+=(y.astype(np.float64)**2).sum(axis=0)
                    pico=max(pico,float(abs(y).max()))
                    trozos+=1
        assert np.isfinite(energia).all() and min(energia)>0 and destino.stat().st_size==muestras*8
        self.audio=dict(muestras=muestras,frecuencia=HZ,canales=2,primera_muestra=inicio,mezcla_desde_el_origen=informe,
            rms_por_canal=np.sqrt(energia/muestras).tolist(),pico=pico,trozos=trozos,sha256_pcm_f32le=sha(destino),
            eventos=dict(Counter(e['nombre'] for e in instantes)),registro=sha(self.raiz/'Sonidos.json'))
        guardar(self.raiz/'Audio.json',self.audio)

    def ejecutar(self):
        try:
            self.recorrido()
            # Las entradas, las entregas y la posición deben sobrevivir igualmente
            # cuando la copia manual se restaura bajo H sin cerrar Chromium.
            for k in ('cuadros','cambios','entradas','tramos','fin','contadores'):
                assert self.plan[k]==self.d[k],('La grabación se aparta del ensayo',k)
            assert self.audio
            self.final()
        except Pausa:
            guardar(self.testigo,self.certificar())
            print('Fragmento guardado. Repite la orden con --reanudar.',flush=True)
            return
        finally:
            self.guardar()
            self.guardar_avance()
            self.b.close()
        if self.op.solo_audio:
            print('Ensayo completo de Web Audio sin capturas.',self.audio,flush=True)
        else:resumen_mp4(self,self.mp4)

if __name__=='__main__':
    p=opciones()
    p.description=__doc__
    p.add_argument('--plan',type=Path,required=True,help='Recorrido.json del ensayo completo con --reiniciar.')
    intervalo.opciones(p)
    p.add_argument('--limite',type=int,help='Pausar después de calcular este número de imágenes nuevas.')
    p.add_argument('--reanudar',action='store_true')
    p.add_argument('--solo-audio',action='store_true',help='Ensayar la mezcla de toda la partida sin capturar imágenes ni codificar vídeo.')
    cfg=p.parse_args()
    assert not cfg.limite or cfg.limite>0
    limitar()
    with sync_playwright() as pw:Toma(pw,cfg).ejecutar()
