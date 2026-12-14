"""Genera un MP4 pequeño de una toma terminada, sin cortes ni interpolación.
Ejemplo: python Pruebas/Tomas/reducir.py Ruta ../Entrega
"""
from pathlib import Path
import tempfile,sys,json,subprocess,re,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from toma import DEST,sha,texto,orden,validar
def generar(nombre,salida,fuente=None):
    if fuente is None:fuente=DEST.parent/'Video' if nombre=='El_segundo_saco' else DEST
    config=json.loads(texto(fuente/(nombre+'.json')))
    src=fuente/(nombre+'.mp4')
    assert config['sha256']==sha(src)
    fps=config['fps_salida']
    n=config['cuadros']
    ancho,alto=(960,540)if n/fps<125 else (832,468)
    if nombre=='El_segundo_saco':ancho,alto=config['ancho'],config['alto']
    meta=9_800_000
    bits=int((meta*8*fps/n-96000-16000)/1000)
    out=salida/('Sepulveda_'+nombre+'.mp4')
    assert out.resolve()!=src.resolve()
    salida.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory()as d:
        log=Path(d)/'pasada'
        tmp=Path(d)/out.name
        opt=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-i',str(src),'-map','0:v:0',
             '-vf',f'scale={ancho}:{alto}:flags=lanczos,setsar=1','-fps_mode','passthrough',
             '-c:v','libx264','-b:v',f'{bits}k','-preset','medium','-threads','2','-pix_fmt','yuv420p',
             '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
             '-passlogfile',str(log)]
        subprocess.run(opt+['-pass','1','-an','-f','null','-'],check=True)
        print(nombre,'primera pasada',fps,n,bits,flush=True)
        # Acotar a la duración exacta del PCM, aun con relleno AAC en el original.
        filtro="atrim=end_sample="+str(config['audio']['muestras'])+",asetpts=PTS-STARTPTS"
        # El AAC de la subida rozaba 0 dBTP tras la segunda codificación.
        margen=-2 if nombre=='Subida' else 0
        if margen:filtro+=f",volume={margen}dB"
        subprocess.run(opt+['-pass','2','-map','0:a:0','-af',filtro,'-c:a','aac','-b:a','96k',
                   '-metadata','title=Sepúlveda · El peso del agua · '+nombre,
                   '-metadata','comment=Ensayo continuo Three.js. Simulación a 60 Hz. Tiempo de presentación independiente del rendimiento.',
                   '-movflags','+faststart',str(tmp)],check=True)
        ds=validar(tmp,ancho,alto,fps,n)
        ticks=orden(['ffprobe','-v','error','-select_streams','v','-show_entries','frame=best_effort_timestamp_time','-of','csv=p=0',str(tmp)])
        t=[float(a.split(',')[0])for a in ticks.splitlines()if a.strip()and a[0].isdigit()]
        assert len(t)==n
        err=max(abs(x-i/fps)for i,x in enumerate(t))
        assert err<.00001
        # Comprobar la salida decodificada a escala de esta versión, sin alterar sus pistas.
        check=subprocess.run(['ffmpeg','-hide_banner','-nostats','-threads','2','-i',str(tmp),
             '-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,encoding='utf-8',check=True)
        nivel=check.stderr.split('Summary:')[-1]
        lufs=float(re.findall(r'I:\s+(-?[0-9.]+) LUFS',nivel)[0])
        pico=float(re.findall(r'Peak:\s+(-?[0-9.]+) dBFS',nivel)[0])
        assert lufs>-50 and pico<=-1.
        assert tmp.stat().st_size<=10*1024*1024
        shutil.copyfile(tmp,out)
        resultado=dict(archivo=out.name,bytes=out.stat().st_size,sha256=sha(out),
             juego_sha256=config.get('juego') or config['fuentes_sha256']['Jugar.html'],original_sha256=config['sha256'],
             cuadros=n,Hz_simulacion=config['Hz_simulacion'],fps_salida=fps,maximo_desvio_del_reloj_s=err,
             LUFS_integrados=lufs,pico_real_dBTP=pico,ajuste_dB=margen,ffprobe=ds,
             alcance='Compresión de la toma fija para el visor. Se conservan el orden y la duración de cada cuadro. No representa los fps reales.')
        out.with_suffix('.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(out.name,out.stat().st_size,sha(out),lufs,pico)
if __name__=='__main__':generar(sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3]) if len(sys.argv)>3 else None)
