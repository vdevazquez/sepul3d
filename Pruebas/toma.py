"""Reproducir a paso fijo y grabar el canvas y la mezcla originales del juego en MP4."""
from contextlib import nullcontext
import argparse, base64, hashlib, json, math, os, shutil, struct, subprocess, sys, tempfile, time
from pathlib import Path
sys.dont_write_bytecode=True
from browser import BASE, abrir, sync_playwright
DEST=BASE/'Tomas'
HZ=48000
TICK=60
TROZO=4096
def sha(f):
    with Path(f).open('rb') as src:
        return hashlib.file_digest(src,'sha256').hexdigest()
def texto(p):
    return p.read_text(encoding='utf-8')
def orden(cmd):
    return subprocess.check_output(cmd,text=True)
def validar(f,ancho,alto,fps,n):
    lineas=json.loads(orden(['ffprobe','-v','error','-show_entries',
        'stream=index,codec_name,codec_type,width,height,avg_frame_rate,start_time,duration,nb_frames,channels,sample_rate',
        '-of','json',str(f)]))['streams']
    imagen,sonido=lineas
    assert (imagen['codec_name'],sonido['codec_name'])==('h264','aac')
    assert (int(imagen['width']),int(imagen['height']))==(ancho,alto)
    assert int(imagen['nb_frames'])==n and imagen['avg_frame_rate']==f'{fps}/1'
    assert int(sonido['channels'])==2 and int(sonido['sample_rate'])==HZ
    assert all(abs(float(p['start_time']))<.001 for p in lineas)
    assert abs(float(imagen['duration'])-n/fps)<.001
    assert abs(float(sonido['duration'])-n/fps)<.002
    subprocess.run(['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-i',str(f),
        '-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    return lineas
def audio(a,n,salida):
    # PCM estéreo entrelazado en coma flotante. Sin ganancia, conversión de tasa ni pistas externas.
    informe=a.evaluate('n=>mezclarToma(n)',n)
    energia=[0.,0.];pico=0.;trozos=0;energia_min=math.inf
    with salida.open('wb') as f:
        for i in range(0,n,TROZO):
            cantidad=min(TROZO,n-i)
            raw=base64.b64decode(a.evaluate('q=>trozoToma(q)',[i,cantidad]),validate=True)
            assert len(raw)==8*cantidad
            f.write(raw)
            v=struct.unpack('<%df'%(cantidad*2),raw)
            izq=sum(x*x for x in v[::2]);der=sum(x*x for x in v[1::2])
            assert math.isfinite(izq+der)
            energia[0]+=izq;energia[1]+=der
            pico=max(pico,max(v),-min(v))
            energia_min=min(energia_min,(izq+der)/(2*cantidad))
            trozos+=1
    assert 0<max(energia) and min(energia)>0 and informe['pasos']>0
    informe.update(sha256_pcm_f32le=sha(salida),trozos=trozos,pico=round(pico,7),
        rms_por_canal=[round(math.sqrt(u/n),7) for u in energia],rms_minimo_por_trozo=round(math.sqrt(energia_min),7))
    return informe
def tomar(pw,cfg,k,fuentes,scratch):
    fps,ancho,alto=cfg.fps,cfg.ancho,cfg.alto
    paso=TICK//fps
    completa=cfg.completa
    maxs=(140 if k=='ruta' else 185) if completa else cfg.segundos
    nombre=('' if completa else 'Prueba_')+('Ruta' if k=='ruta' else 'Subida')
    carpeta=scratch/nombre
    carpeta.mkdir(exist_ok=cfg.reanudar)
    previos=sorted(carpeta.glob('f??????.jpg')) if cfg.reanudar else []
    assert all(f.name==f'f{i:06}.jpg' for i,f in enumerate(previos))
    # Reconstruye los estados de cámara, animación y audio. La GPU vuelve
    # a dibujar al menos ocho imágenes anteriores y se cotejan las cinco
    # últimas, byte a byte, antes de aceptar ningún cuadro nuevo.
    reutilizados=max(0,len(previos)-8)
    assert not (carpeta/(nombre+'.mp4')).exists(), 'La toma ya terminó'
    errores=[]
    firma=hashlib.sha256()
    t0=time.monotonic()
    print(nombre,fuentes['Jugar.html'],ancho,alto,fps,'CPU',sorted(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else 'predeterminada',flush=True)
    b,a=abrir(pw,ancho,alto,game=scratch/'Jugar.html')
    a.on('pageerror',lambda e: errores.append(str(e)))
    try:
        version=b.version
        a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=180000)
        if cfg.cruces and k=='ruta':a.evaluate(texto(scratch/'maniobra.js'))
        if cfg.balcon and k=='ruta':a.evaluate(texto(scratch/'balcon.js'))
        a.evaluate(texto(scratch/'reproducir.js'),dict(kind=k,debug=False,scale=1,sombras=not cfg.sin_sombras))
        a.evaluate(texto(scratch/'AudioToma.js'),dict(segundos=maxs,hz=HZ))
        ajustes=a.evaluate("""()=>{
          const gl=game.stage.renderer.getContext(),opt=game.opt
          return {ancho:gl.drawingBufferWidth,alto:gl.drawingBufferHeight,modelos:game.totalModelos,
            escala:opt.scale,sombras:opt.light,arboles:opt.trees,coches:opt.cars,minutoSolar:opt.solar,
            gpu:gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}
        }""")
        assert [ajustes['ancho'],ajustes['alto']]==[ancho,alto]
        print('Modelos cargados',ajustes,flush=True)
        n=0
        comienzo=time.monotonic()
        diferentes=set()
        if reutilizados:
            a.evaluate("""()=>{const t=game.stage;window.dibujoGuardado=t.renderizar;
                    if(typeof t.renderizar!=='function')throw Error('Escena sin renderizar');
                    t.renderizar=()=>{}}""")
            while n<reutilizados:
                fin=min(n+75,reutilizados)
                a.evaluate('([desde,hasta,paso])=>{for(let j=desde;j<hasta;j++)advance(j*paso,false)}',[n,fin,paso])
                for foto in previos[n:fin]:
                    bruto=foto.read_bytes()
                    assert bruto[:2]==b'\xff\xd8' and bruto[-2:]==b'\xff\xd9',foto
                    firma.update(bruto);diferentes.add(hashlib.sha256(bruto).digest())
                n=fin
            a.evaluate('()=>game.stage.renderizar=dibujoGuardado')
            print(n,'cuadros recalculados. Comienza la comprobación de continuidad.',flush=True)
        while True:
            objetivo=n*paso
            r=a.evaluate('t=>advance(t[0],t[1])',[objetivo,objetivo<maxs*TICK])
            assert not errores,errores
            if r['done'] or objetivo>=maxs*TICK:break
            assert r['i']==objetivo
            bruto=base64.b64decode(r['img'],validate=True)
            assert bruto.startswith(bytes.fromhex('ffd8')) and bruto.endswith(bytes.fromhex('ffd9'))
            foto=carpeta/f'f{n:06}.jpg'
            if n<len(previos):
                previo=foto.read_bytes()
                coincide=bruto==previo
                print(n,'idéntico' if coincide else 'distinto',flush=True)
                assert n<len(previos)-5 or coincide,'No se puede continuar la toma sin repetirla'
                bruto=previo
            else:
                foto.write_bytes(bruto)
            firma.update(bruto);diferentes.add(hashlib.sha256(bruto).digest())
            n+=1
            if n==1 or n%(fps*5)==0:
                print(f'{nombre} · {n} cuadros · {n/fps:.2f} s de vídeo · {time.monotonic()-comienzo:.1f} s de captura',flush=True)
        ticks=r['i']
        assert 0<=n*paso-ticks<paso and n==math.ceil(ticks/paso)
        assert len(diferentes)>=n*.98
        assert r['done'] or not completa,'El recorrido no llegó al final dentro del margen.'
        registro=a.evaluate('({eventos:record,muestras:metrics,estado:game.w.info})')
        if completa:
            assert registro['estado']=='Fin del recorrido.',registro
            eventos=registro['eventos']
            if k=='subida':
                assert len(eventos)==2 and eventos[0][1]>90 and eventos[1][1]<.2
                assert all(e[2]=='Fin del recorrido.' for e in eventos)
            else:
                assert len(eventos)==(5 if cfg.cruces else 3) and eventos[-1][1]>186 and all(e[1] is True for e in eventos[:-1])
                if cfg.cruces:
                    c=a.evaluate('controlesCruce')
                    assert c['antes'] and all(v[k]['ramal'] for v in c['vecinos'] for k in ('elvira','mula')),c
                    registro['cruces']=c
        mezcla=audio(a,n*HZ//fps,carpeta/'audio.f32le')
        assert abs(mezcla['tiempoAudio']-(ticks-1)/TICK)<.00001
        assert not errores,errores
    finally:
        b.close()
    mp4=carpeta/(nombre+'.mp4')
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-filter_threads','2','-framerate',str(fps),
         '-start_number','0','-i','f%06d.jpg','-f','f32le','-ar',str(HZ),'-ac','2','-i','audio.f32le',
         '-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','veryfast','-crf','17','-threads','2',
         '-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709',
         '-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','160k','-movflags','+faststart',mp4.name]
    subprocess.run(cmd,cwd=carpeta,check=True)
    pistas=validar(mp4,ancho,alto,fps,n)
    info={'metodo':'Reproducción de Three.js a paso fijo. Los FPS de la película son una frecuencia de salida elegida, independiente del rendimiento del equipo.',
          'recorrido':k,'completa':r['done'],'fuentes_sha256':fuentes,'navegador':'Chromium '+version,
          'ffmpeg':orden(['ffmpeg','-version']).splitlines()[0],'codificacion':cmd,'ajustes':ajustes,
          'Hz_simulacion':TICK,'pasos':ticks,'CPU_max':cfg.hilos,'duracion_simulada_s':ticks/TICK,
          'fps_salida':fps,'cuadros':n,'cuadros_distintos':len(diferentes),'duracion_video_s':n/fps,
          'primera_muestra_s':0,'ultima_muestra_s':(n-1)/fps,'redondeo_final_s':(n*paso-ticks)/TICK,
          'sha256_jpeg_concatenados':firma.hexdigest(),'audio':mezcla,'ffprobe':pistas,
          'campos_muestras':['segundo','distanciaEje','desvio','este','norte','brazo','zCamara','velocidad','ramal','yaw'],
          'errores':errores,**registro,'sha256':sha(mp4)}
    if previos:info['reanudacion']={'previos':len(previos),'coincidencias_finales':min(len(previos),5)}
    ficha=mp4.with_suffix('.json')
    ficha.write_text(json.dumps(info,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    for f in [mp4,ficha]:shutil.copyfile(f,cfg.salida/f.name)
    for tag,i in [('inicio',0),('medio',n//2),('fin',n-1)]:
        shutil.copyfile(carpeta/f'f{i:06}.jpg',cfg.salida/f'{nombre}_{tag}.jpg')
    print(nombre,mp4.stat().st_size,'bytes',n,'cuadros',pistas,'audio',mezcla,
          'segundos de proceso',round(time.monotonic()-t0,1),flush=True)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('recorrido',nargs='?',default='ruta',choices=['ruta','subida','ambos'])
    parser.add_argument('--completa',action='store_true',help='Seguir hasta fin de recorrido. En subida se enlaza el descenso.')
    parser.add_argument('--reanudar',action='store_true',help='Continuar una captura interrumpida con comprobación de continuidad.')
    parser.add_argument('--segundos',type=int,default=5,help='Duración de la prueba breve')
    parser.add_argument('--ancho',type=int,default=960)
    parser.add_argument('--alto',type=int,default=540)
    parser.add_argument('--fps',type=int,choices=[10,12,15,20,30,60],default=12)
    parser.add_argument('--sin-sombras',action='store_true')
    parser.add_argument('--cruces',action='store_true',help='Mirar el castillo y soltar el ramal tras los dos cruces.')
    parser.add_argument('--balcon',action='store_true',help='Prolongar la mirada al balcón en la plaza. Implica --cruces.')
    parser.add_argument('--salida',type=Path,default=DEST,help='Destino de vídeo, ficha y tres imágenes.')
    parser.add_argument('--juego',type=Path,default=BASE.parent/'PrototipoWeb'/'Jugar.html')
    parser.add_argument('--hilos',type=int,default=4,help='Máximo de CPU lógicas para el proceso y los hijos, si el sistema admite afinidad')
    parser.add_argument('--trabajo',type=Path,help='Carpeta nueva en la que conservar las imágenes brutas, el sonido y las entradas')
    cfg=parser.parse_args()
    if cfg.balcon:cfg.cruces=True
    assert cfg.ancho>0 and cfg.alto>0 and cfg.ancho%2==cfg.alto%2==0
    assert cfg.segundos>0
    assert cfg.hilos>0
    if hasattr(os,'sched_setaffinity'):
        os.sched_setaffinity(0,sorted(os.sched_getaffinity(0))[-cfg.hilos:])
    cfg.salida.mkdir(parents=True,exist_ok=True)
    if cfg.reanudar:assert cfg.trabajo and cfg.trabajo.is_dir()
    if cfg.trabajo:cfg.trabajo.mkdir(parents=True,exist_ok=cfg.reanudar)
    with (nullcontext(cfg.trabajo) if cfg.trabajo else tempfile.TemporaryDirectory(prefix='sepulveda_toma_')) as t:
        scratch=Path(t)
        fuentes={}
        for f in [cfg.juego,BASE/'reproducir.js',BASE/'AudioToma.js',BASE/'browser.py',Path(__file__)] + ([BASE/'maniobra.js'] if cfg.cruces else []) + ([BASE/'balcon.js'] if cfg.balcon else []):
            p=scratch/('Jugar.html' if f==cfg.juego else f.name)
            if cfg.reanudar and f.name!='toma.py':
                assert sha(p)==sha(f),'Cambió la fuente '+p.name
            elif cfg.reanudar:
                p=scratch/'continuar_toma.py'
                shutil.copyfile(f,p)
                fuentes['toma.py']=sha(scratch/'toma.py')
            else:shutil.copyfile(f,p)
            fuentes[p.name]=sha(p)
        with sync_playwright() as pw:
            for k in (['ruta','subida'] if cfg.recorrido=='ambos' else [cfg.recorrido]):
                tomar(pw,cfg,k,fuentes,scratch)
if __name__=='__main__':main()
