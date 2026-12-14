"""Controles de imagen y mezcla sobre el MP4 identificado por su propia ficha."""
from pathlib import Path
import json,sys,subprocess,re
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
from toma import sha,validar,HZ
from control import limitar
def analizar(f,ancho,alto,fps,n,eventos=()):
    import numpy as np
    pistas=validar(f,ancho,alto,fps,n)
    assert n%1==0 and n>0
    def ff(tipo,*args,datos=False):
        p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-loglevel','info','-xerror',
            '-threads','1','-filter_threads','1','-i',str(f),'-map','0:'+tipo+':0',*args,'-'],
            capture_output=True,check=True)
        return p.stdout if datos else p.stderr.decode(errors='replace')
    # Relojes de presentación de los fotogramas realmente descodificados.
    out=subprocess.check_output(['ffprobe','-v','error','-threads','1','-select_streams','v:0',
        '-show_entries','frame=best_effort_timestamp_time','-of','json',str(f)])
    pts=[float(z['best_effort_timestamp_time'])for z in json.loads(out)['frames']]
    assert len(pts)==n
    errores=[abs(t-i/fps)for i,t in enumerate(pts)]
    assert max(errores)<.000002
    # El mismo umbral de la revisión ciega 4. Durante los diálogos la interfaz queda quieta.
    resumen=dict(criterio='A 288 × 162 en gris, más del 0,25 % de píxeles con diferencia de al menos diez niveles.',
        cambios=0,quietas=0,quietud_maxima_s=0)
    viajes=resumen['dos_segundos_centrales']={}
    for e in eventos:
        if e['nombre'].startswith('Viaje_') and e['nombre'].endswith('_mitad'):
            centro=e['cuadro']
            viajes[e['nombre'].removesuffix('_mitad')]=dict(desde=centro-fps,hasta=centro+fps,cambios=0,quietas=0)
    proceso=subprocess.Popen(['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-filter_threads','1',
        '-i',str(f),'-map','0:v:0','-vf','scale=288:162:flags=area','-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
    anterior=None;lon=0;cuadros=0
    with proceso as p:
        while pix:=p.stdout.read(288*162):
            assert len(pix)==288*162
            imagen=np.frombuffer(pix,dtype=np.uint8).astype(np.int16)
            if anterior is not None:
                cambia=np.count_nonzero(np.abs(imagen-anterior)>=10)>.0025*imagen.size
                resumen['cambios' if cambia else 'quietas']+=1
                for v in viajes.values():
                    if v['desde']<cuadros<=v['hasta']:v['cambios' if cambia else 'quietas']+=1
                lon=0 if cambia else lon+1
                resumen['quietud_maxima_s']=max(resumen['quietud_maxima_s'],lon/fps)
            anterior=imagen;cuadros+=1
        assert p.wait()==0
    assert cuadros==n
    bruto=ff('a','-threads','1','-c:a','pcm_f32le','-f','f32le',datos=True)
    total=n*HZ//fps
    y=np.frombuffer(bruto,dtype='<f4').reshape(-1,2)
    # Un bloque AAC puede llevar relleno al final. Evaluar la duración presentada.
    assert 0<=len(y)-total<1024,(total,len(y))
    y=y[:total]
    assert np.isfinite(y).all()
    rms=np.sqrt(np.einsum('ij,ij->j',y,y,dtype=np.float64)/total)
    assert min(rms)>0
    s=ff('a','-af','silencedetect=noise=-68dB:d=0.030','-f','null')
    silencios=[float(z)for z in re.findall(r'silence_start: ([\d.]+)',s)]
    l=ff('a','-af','ebur128=peak=true:framelog=verbose','-f','null').split('Summary:')[-1]
    numero=lambda k:float(re.search(k+r':\s*([-+.\d]+)',l).group(1))
    return dict(pistas=pistas,pts_error_max_s=max(errores),imagen=resumen,sonido=dict(
            rms_estereo=rms.tolist(),muestras=total,silencios_68dB_30ms=silencios,
            LUFS=numero('I'),LRA=numero('LRA'),pico_dBTP=numero('Peak')))
def comprobar(p):
    d=json.loads(p.with_suffix('.json').read_text(encoding='utf8'))
    f=p.with_suffix('.mp4')
    assert sha(f)==d['sha256'] and f.stat().st_size==d['bytes']
    w,h,fps,n=d['ancho'],d['alto'],d['fps_salida'],d['cuadros']
    assert d['pasos']==n*60//fps and d['audio']['muestras']==n*HZ//fps
    assert d['primero']+n==d['fin_exclusivo']
    r=analizar(f,w,h,fps,n,d['eventos'])
    assert not r['sonido']['silencios_68dB_30ms'],r['sonido']
    assert r['sonido']['pico_dBTP']<=0 and r['sonido']['LUFS']<-8
    for a,b in zip(d['audio']['rms_por_canal'],r['sonido']['rms_estereo'],strict=True):assert .75<a/b<1.25
    print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=='__main__':
    limitar()
    for f in sys.argv[1:]:comprobar(Path(f))
