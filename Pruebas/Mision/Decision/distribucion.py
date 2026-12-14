"""Preparar una copia de tamaño limitado con los créditos del proyecto incluidos en el MP4."""
from pathlib import Path
import argparse,hashlib,json,math,subprocess,sys,tempfile
sys.dont_write_bytecode=True
from control import D,sha,limitar,guardar
from comprobar import analizar
from indice_pelicula import indice

NOMBRES={
    'El_silencio':'El silencio de Elvira',
    'El_pacto':'El pacto con Sol',
    'La_descarga':'La segunda entrega y el amanecer',
    'El_ultimo_viaje':'El último viaje al corral',
    'Piloto':'Prueba de decisión',
}

def leer(p):
    return json.loads(p.read_text(encoding='utf8'))

def ffprobe(video,*opciones):
    return json.loads(subprocess.check_output(['ffprobe','-v','error',*opciones,'-of','json',str(video)]))

def pista(f):
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-i',str(f),
        '-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-']
    etiqueta,suma=subprocess.check_output(cmd).decode().strip().split('=')
    assert etiqueta=='SHA256' and len(suma)==64
    return suma

def verificar_cuadros(video,ficha):
    h=hashlib.sha256()
    carpeta=video.parent/'Cuadros'
    for k in range(ficha['cuadros']):
        f=carpeta/f'f{k:06}.jpg'
        h.update(f.read_bytes())
    assert not (carpeta/f"f{ficha['cuadros']:06}.jpg").exists()
    assert h.hexdigest()==ficha['sha256_jpeg_concatenados']
    return carpeta/'f%06d.jpg'

def preparar(op):
    original=op.video.resolve()
    nombre=original.stem
    d=leer(original.with_suffix('.json'))
    n,fps=d['cuadros'],d['fps_salida']
    assert d['sha256']==sha(original) and d['bytes']==original.stat().st_size
    assert d['duracion_s']==n/fps and d['pasos']==n*60//fps
    assert d['analisis']['sonido']['silencios_68dB_30ms']==[]
    guion=original.parent/'Recorrido.json'
    registro=None
    if guion.is_file():
        assert sha(guion)==d['registro']
        registro=leer(guion)
    creditos=op.creditos.read_bytes()
    atribucion=creditos.decode('utf8')
    for s in ('LiDAR-PNOA-cob3','Dirección General del Catastro','OpenStreetMap','ITACyL','https://creativecommons.org/licenses/by/4.0/'):
        assert s in atribucion,s
    limite=op.tope or (96_000_000 if nombre in ('El_pacto','El_ultimo_viaje') else 9_800_000)
    assert limite>0
    titulo='Sepúlveda · El peso del agua · '+NOMBRES[nombre]
    descripcion=('Partida continua en Three.js a paso fijo de 60 Hz. La cadencia del vídeo es independiente '
        'del rendimiento de la máquina. Maqueta en estudio y personajes ficticios.')
    autorias='Obra derivada de datos IGN y SCNE, Junta de Castilla y León e ITACyL, Dirección General del Catastro y © colaboradores de OpenStreetMap. Créditos y licencias en los comentarios.'
    meta={'title':titulo,'comment':atribucion,'copyright':autorias,'description':descripcion}
    salida=op.destino.resolve()
    salida.mkdir(parents=True,exist_ok=True)
    entrega=salida/('Sepulveda_'+nombre+'.mp4')
    anexo=salida/(entrega.stem+'_Creditos.txt')
    guia=salida/(entrega.stem+'_Marcas.txt')
    assert all(not f.exists() for f in (entrega,anexo,guia,entrega.with_suffix('.json')))
    base=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-filter_threads','1']
    entrada=['-i',str(original)]
    etiquetas=['-map_metadata','-1']
    for k,v in meta.items():etiquetas+=['-metadata',k+'='+v]
    etiquetas+=['-movflags','+faststart']
    paquete=pista(original)
    ancho,alto=d['ancho'],d['alto']
    tasas=[]
    with tempfile.TemporaryDirectory(dir=salida) as t:
        temp=Path(t)
        f=temp/'Copia.mp4'
        if d['bytes']+len(creditos)+16384<=limite:
            accion='Conservar las dos pistas del original y añadir los créditos.'
            subprocess.run(base+entrada+['-map','0:v:0','-map','0:a:0','-c','copy']+etiquetas+[str(f)],check=True)
        else:
            accion='Codificar las imágenes JPEG de la partida en dos pasadas y conservar la misma pista AAC.'
            patron=verificar_cuadros(original,d)
            if nombre=='El_silencio' and ancho>960:
                assert alto*16==ancho*9
                ancho,alto=960,540
            paquetes=ffprobe(original,'-select_streams','a:0','-show_entries','packet=size')['packets']
            presupuesto=limite*.984-sum(int(p['size'])+5 for p in paquetes)-n*24-len(creditos)-22000
            kbps=math.floor(8*presupuesto*fps/n/1000)
            imagen=['-framerate',str(fps),'-start_number','0','-i',str(patron)]
            filtro=f'scale={ancho}:{alto}:flags=lanczos:out_color_matrix=bt709:out_range=tv,setsar=1'
            for intento in range(3):
                assert kbps>=100,('Tope demasiado bajo para el vídeo',limite,kbps)
                tasas.append(kbps)
                video=['-map','0:v:0','-vf',filtro,'-fps_mode','passthrough',
                   '-c:v','libx264','-b:v',str(kbps)+'k','-preset','medium','-threads','1','-pix_fmt','yuv420p',
                   '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
                   '-passlogfile',str(temp/('pasada'+str(intento)))]
                subprocess.run(base+imagen+video+['-pass','1','-an','-f','null','-'],check=True)
                print(nombre,'primera pasada',fps,n,kbps,'kb/s',flush=True)
                subprocess.run(base+imagen+['-threads','1']+entrada+video+[
                    '-pass','2','-map','1:a:0','-c:a','copy',*etiquetas,'-y',str(f)],check=True)
                if f.stat().st_size<=limite:break
                kbps=math.floor(kbps*limite/f.stat().st_size*.98)
        assert f.stat().st_size<=limite
        leidas=ffprobe(f,'-show_entries','format_tags')['format']['tags']
        for k,v in meta.items():assert leidas[k]==v,k
        assert pista(f)==paquete
        control=analizar(f,ancho,alto,fps,n,d['eventos'])
        assert not control['sonido']['silencios_68dB_30ms']
        assert control['sonido']['muestras']==d['audio']['muestras']
        assert control['sonido']['rms_estereo']==d['analisis']['sonido']['rms_estereo']
        assert control['sonido']['pico_dBTP']<=0
        anexo.write_bytes(leidas['comment'].encode('utf8'))
        assert sha(anexo)==sha(op.creditos)
        info=dict(archivo=entrega.name,bytes=f.stat().st_size,tope_bytes=limite,sha256=sha(f),
            juego_sha256=d['html'],original_sha256=sha(original),fuente_jpeg=d['sha256_jpeg_concatenados'],
            distribucion_py=sha(__file__),indice_py=sha(D/'indice_pelicula.py'),ffmpeg=subprocess.check_output(['ffmpeg','-version']).decode().splitlines()[0],
            atribucion=dict(archivo=anexo.name,sha256=sha(anexo),metadatos=list(meta),lectura_exacta=True),
            titulo=titulo,alcance=descripcion,procedimiento=accion,ancho=ancho,alto=alto,tasas_kbps=tasas,
            cuadros=n,Hz_simulacion=d['Hz_simulacion'],fps_salida=fps,maximo_desvio_del_reloj_s=control['pts_error_max_s'],
            LUFS_integrados=control['sonido']['LUFS'],pico_real_dBTP=control['sonido']['pico_dBTP'],ajuste_dB=0,
            aac_identico_sha256=paquete,ffprobe=control['pistas'],comprobacion=control)
        info['indice']=indice(d,info,guia,registro)
        f.replace(entrega)
        guardar(entrega.with_suffix('.json'),info)
        print(entrega,info['bytes'],info['sha256'],info['pico_real_dBTP'],'dBTP',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video',type=Path)
    p.add_argument('destino',type=Path)
    p.add_argument('--creditos',type=Path,default=D.parents[2]/'Content/Datos/Creditos.txt')
    p.add_argument('--tope',type=int,help='Tamaño máximo en bytes. El valor predeterminado depende de la duración de la toma.')
    limitar()
    preparar(p.parse_args())
