"""Verificar las películas terminadas y su reloj sin arrancar el motor gráfico."""
from pathlib import Path
import math, json, os, sys, struct, subprocess
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from toma import BASE, DEST, HZ, TROZO, sha, texto, orden, validar
def control_sonido(video,mezcla):
    total=mezcla['muestras']
    leidas=0
    energia=[0.,0.]
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-i',str(video),
         '-map','0:a:0','-threads','2','-f','f32le','-c:a','pcm_f32le','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        while bloque:=proc.stdout.read(TROZO*8):
            assert len(bloque)%8==0
            n=len(bloque)//8
            x=struct.unpack('<%df'%(n*2),bloque)
            fin=2*max(0,min(total-leidas,n))
            energia[0]+=sum(a*a for a in x[:fin:2])
            energia[1]+=sum(a*a for a in x[1:fin:2])
            leidas+=n
        assert proc.wait()==0
    # El último bloque AAC puede llevar relleno. Se compara solo la parte presentada.
    assert abs(leidas-total)<1024
    rms=[math.sqrt(v/total) for v in energia]
    assert all(.75<a/b<1.25 for a,b in zip(rms,mezcla['rms_por_canal']))
    print('RMS del AAC descodificado',*[round(v,5) for v in rms])
def comprobar(p):
    d=json.loads(texto(p))
    video=p.with_suffix('.mp4')
    assert sha(video)==d['sha256']
    n=d['cuadros'];fps=d['fps_salida'];ticks=d['pasos'];hz=d['Hz_simulacion']
    assert hz==60 and n==math.ceil(ticks*fps/hz)
    assert 0<=d['redondeo_final_s']<1/fps
    assert len(d['muestras'])==ticks//30
    assert not d['errores']
    for i,fila in enumerate(d['muestras']):
        assert fila[0]==(i+1)*.5
        assert all(math.isfinite(x) for x in fila)
    if d['completa']:
        assert d['estado']=='Fin del recorrido.'
        if d['recorrido']=='subida':
            assert len(d['eventos'])==2
            assert d['eventos'][0][1]>90 and d['eventos'][1][1]<.2
        else:
            assert d['eventos'][-1][1]>186
    mezcla=d['audio']
    assert mezcla['frecuencia']==HZ and mezcla['muestras']==n*HZ//fps
    assert mezcla['canales']==2 and min(mezcla['rms_por_canal'])>0 and mezcla['pico']>0
    assert mezcla['trozos']==math.ceil(mezcla['muestras']/TROZO)
    assert abs(mezcla['tiempoAudio']-(ticks-1)/hz)<.00001
    pistas=validar(video,d['ajustes']['ancho'],d['ajustes']['alto'],fps,n)
    for a,b in zip(pistas,d['ffprobe']):
        for k in ['duration','start_time']:
            assert abs(float(a[k])-float(b[k]))<.002
        assert a['codec_name']==b['codec_name']
    # H.264 puede ordenar paquetes para descodificación. La prueba ordena por instante de presentación.
    pts=json.loads(orden(['ffprobe','-v','error','-select_streams','v:0','-show_packets',
        '-show_entries','packet=pts_time','-of','json',str(video)]))['packets']
    assert len(pts)==n
    t=sorted(float(f['pts_time']) for f in pts)
    assert max(abs(j/fps-u) for j,u in enumerate(t))<.000002
    control_sonido(video,mezcla)
    print(f'{video.name} · {len(t)} imágenes · {ticks} pasos · {mezcla["muestras"]} muestras por canal · cadencia válida')
    if p.name=='Prueba_Ruta.json' and (DEST/'Ligera.json').exists():
        corto=json.loads(texto(DEST/'Ligera.json'))
        assert sha(DEST/'Ligera_150.jpg')==corto['muestras'][2]['sha256_jpeg']
        if corto['sha256_juego']==d['fuentes_sha256']['Jugar.html'] and ticks==300:
            if mezcla['sha256_pcm_f32le']==corto['audio']['sha256_pcm_f32le']:
                print('El audio previo a la compresión coincide byte a byte con la ejecución ligera.')
            else:
                campos=['pasos','frecuencia','muestras','rms_por_canal','pico','ultimaCampana','ultimoTema']
                diferencias=[c for c in campos if mezcla[c]!=corto['audio'][c]]
                print('Las huellas PCM difieren. Otras diferencias en los indicadores de mezcla',diferencias)
    actual=BASE.parent/'PrototipoWeb'/'Jugar.html'
    if actual.exists() and sha(actual)!=d['fuentes_sha256']['Jugar.html']:
        print('La grabación pertenece a una copia distinta del juego.',d['fuentes_sha256']['Jugar.html'])
def main():
    if hasattr(os,'sched_setaffinity'):
        os.sched_setaffinity(0,sorted(os.sched_getaffinity(0))[-2:])
    ruta=Path(sys.argv[1]) if len(sys.argv)>1 else DEST
    informes=[p.with_suffix('.json') for p in sorted(ruta.glob('*.mp4'))]
    if not informes:raise SystemExit('Aún no hay películas terminadas.')
    for p in informes:comprobar(p)
if __name__=='__main__':main()
