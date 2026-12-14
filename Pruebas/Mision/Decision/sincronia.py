"""Comparar los eventos del juego, la mezcla original y el AAC descodificado."""
from pathlib import Path
import argparse,json,re,subprocess,tempfile,sys
sys.dont_write_bytecode=True
from control import limitar,guardar,sha
from toma import HZ

def leer(f):
    return json.loads(f.read_text(encoding='utf8'))

def contrastar(mp4,datos=None,carpeta=None):
    import numpy as np
    d=datos if datos is not None else leer(mp4.with_suffix('.json'))
    carpeta=carpeta or mp4.parent
    audio=d['audio']
    assert d['sha256']==sha(mp4)
    assert audio['sha256_pcm_f32le']==sha(carpeta/'mezcla.f32le')
    assert audio['registro']==sha(carpeta/'Sonidos.json')
    assert d['registro']==sha(carpeta/'Recorrido.json')
    r=leer(carpeta/'Recorrido.json')
    sonidos=leer(carpeta/'Sonidos.json')
    n=audio['muestras']
    fps=d['fps_salida']
    assert n==d['cuadros']*HZ//fps
    def muestra(i):return (i-d['primero'])*HZ//fps
    for e in sonidos:
        assert e['muestra']==e['paso']*HZ//60-audio['primera_muestra']
        assert 0<=e['muestra']<n
    ventanas=[(0,'principio'),(n-1,'final')]
    for cambio in r['cambios']:
        accion=cambio['evento']['accion']
        m=muestra(cambio['cuadro'])
        if accion in ('pacto','callar','aceptar') and 0<=m<n:
            assert any(e['muestra']==m and e['nombre']=='chime' and e['argumentos'][0]==590 for e in sonidos)
            ventanas.append((m,accion))
        if accion=='escuchar' and 0<=m<n:
            assert any(e['muestra']==m and e['nombre']=='cloth' and e['argumentos'][0]==.052 for e in sonidos)
            ventanas.append((m,accion))
    sonidos_pasos=[e['muestra'] for e in sonidos if e['nombre']=='foot']
    if sonidos_pasos:
        for i in sorted({0,len(sonidos_pasos)//2,len(sonidos_pasos)-1}):
            ventanas.append((sonidos_pasos[i],'pisada'))
    apoyos=[]
    for e in r['eventos']:
        if not e['nombre'].endswith('_inicio') or not e['porte']:continue
        # El reloj de la mezcla se fija al empezar cada paso de simulación.
        # Una pisada dentro de un paso suena como máximo 1/60 s antes.
        inicio=muestra(e['cuadro'])
        marcas=e.get('marcas') or {'deja':e['porte']-.63}
        esperado=[('drop',marcas['deja'])]
        if 'toma' in marcas:
            esperado.append(('cloth',marcas['toma']))
            esperado.extend(('foot',t) for t in marcas['pisadas'])
        for nombre,t in esperado:
            previsto=inicio+round(t*HZ)
            if not 0<=previsto<n:continue
            sonidos_cerca=[u for u in sonidos if u['nombre']==nombre and u['traslado'] is not None
                           and abs(previsto-u['muestra'])<=HZ//60+1]
            assert len(sonidos_cerca)==1,(e['nombre'],nombre,t,sonidos_cerca)
            golpe=sonidos_cerca[0]
            m=golpe['muestra']
            assert abs((m-inicio)/HZ+1/60-golpe['traslado'])<1e-7
            apoyos.append(dict(porte=e['nombre'],evento=nombre,muestra=m,diferencia_s=(m-previsto)/HZ))
            ventanas.append((m,e['nombre'].removesuffix('_inicio')+' · '+nombre))
    res=[]
    cortes=[]
    longitud,margen=4096,512
    with tempfile.TemporaryFile(dir=carpeta) as salida:
        subprocess.run(['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-filter_threads','1',
            '-i',str(mp4),'-map','0:a:0','-threads','1','-c:a','pcm_f32le','-f','f32le','-'],stdout=salida,check=True)
        assert 0<=salida.tell()-8*n<8*1024
        original=np.memmap(carpeta/'mezcla.f32le',mode='r',dtype='<f4',shape=(n,2))
        pelicula=np.memmap(salida,mode='r',dtype='<f4',shape=(n,2))
        # Los tramos de la revisión 4 pertenecen a otro archivo. Alinear los
        # cuatro primeros por fracción del traslado y los tres últimos por alba.
        if not d['piloto'] and d['ruta']=='pacto':
            hitos={e['nombre']:muestra(e['cuadro']) for e in r['eventos']}
            inicio=hitos['Viaje_2_entregar_inicio']
            alba=hitos['Viaje_2_entregar_fin']
            def situar(t):
                if t<17.60:return inicio+round((t-7.64)*(alba-inicio)/(17.60-7.64))
                return alba+round((t-17.60)*HZ)
            for a,b in [(9.371,9.474),(10.395,10.505),(12.763,12.875),(14.161,14.261),
                        (17.689,17.801),(21.235,21.384),(22.489,22.600)]:
                i,j=situar(a),situar(b)
                tramo=dict(origen_decision_A_s=[a,b],ventana_s=[i/HZ,j/HZ])
                for k,datos in [('pcm',original),('aac',pelicula)]:
                    nivel=abs(datos[i:j]).max(axis=1)
                    ventanas_cortas=np.lib.stride_tricks.sliding_window_view(nivel,round(.030*HZ))
                    minimo=float(ventanas_cortas.max(axis=1).min())
                    assert minimo>10**(-68/20),(k,tramo)
                    tramo[k+'_minimo_de_picos_30ms_dBFS']=float(20*np.log10(minimo))
                cortes.append(tramo)
        for m,nombre in sorted(ventanas):
            ini=max(margen,min(m-512,n-margen-longitud))
            ref=original[ini:ini+longitud].mean(axis=1,dtype=np.float64)
            ref-=ref.mean()
            prueba=pelicula[ini-margen:ini+longitud+margen].mean(axis=1,dtype=np.float64)
            sumas=np.concatenate(([0.],np.cumsum(prueba**2)))
            normas=np.sqrt((sumas[longitud:]-sumas[:-longitud])*np.dot(ref,ref))
            correlacion=np.correlate(prueba,ref,'valid')/normas
            indice=int(np.argmax(correlacion))
            res.append(dict(evento=nombre,muestra=m,cuadro=m*fps//HZ,desfase_muestras=indice-margen,
                correlacion=float(correlacion[indice])))
        del pelicula,original
    informe=dict(muestras=n,frecuencia=HZ,ventana=longitud,radio_de_busqueda=margen,
        apoyos=apoyos,comprobaciones=res,intervalos_revision_4=cortes)
    if datos is None:
        informe=dict(mp4=d['sha256'],**informe)
        guardar(mp4.with_name(mp4.stem+'_Sincronia.json'),informe)
    for v in res:
        print(v['evento'],v['cuadro'],'· desfase',v['desfase_muestras'],'muestras · correlación',round(v['correlacion'],5))
        assert abs(v['desfase_muestras'])<=4 and v['correlacion']>.90,v
    return informe

def ensayar(carpeta):
    """Comprobar el audio de una partida antes de invertir tiempo en la captura."""
    d=leer(carpeta/'Configuracion.json')
    r=leer(carpeta/'Recorrido.json')
    audio=leer(carpeta/'Audio.json')
    assert r['apta'] and d['html']==r['html'] and d['fps_salida']==r['fps_salida']
    assert d['fin_exclusivo']<=r['cuadros'] and d['primero']>=0
    assert audio['frecuencia']==HZ and audio['canales']==2
    assert audio['primera_muestra']==d['primero']*HZ//d['fps_salida']
    pcm=carpeta/'mezcla.f32le'
    assert pcm.stat().st_size==audio['muestras']*8 and sha(pcm)==audio['sha256_pcm_f32le']
    base=['ffmpeg','-hide_banner','-nostats','-xerror','-threads','1','-filter_threads','1']
    with tempfile.TemporaryDirectory(dir=carpeta) as tmp:
        aac=Path(tmp)/'Ensayo.m4a'
        subprocess.run(base+['-v','error','-f','f32le','-ar',str(HZ),'-ac','2','-i',str(pcm),
            '-threads','1','-c:a','aac','-b:a','160k','-movflags','+faststart',str(aac)],check=True)
        ficha=dict(**d,audio=audio,cuadros=d['fin_exclusivo']-d['primero'],
            registro=sha(carpeta/'Recorrido.json'),sha256=sha(aac))
        informe=contrastar(aac,ficha,carpeta)
        niveles=subprocess.run(base+['-i',str(aac),'-af',
            'silencedetect=noise=-68dB:d=0.030,ebur128=peak=true:framelog=verbose',
            '-f','null','-'],capture_output=True,check=True).stderr.decode()
        silencios=[x for x in niveles.splitlines() if 'silence_start:' in x]
        nivel=niveles.split('Summary:')[-1]
        def cifra(k):
            return float(re.search(k+r':\s*([-+.\d]+)',nivel).group(1))
        resumen=dict(LUFS=cifra('I'),LRA=cifra('LRA'),pico_dBTP=cifra('Peak'))
        informe.update(criterio='Ensayo de sonido en AAC antes del montaje. No se ha comprobado el vídeo en esta prueba.',
            html=d['html'],registro=ficha['registro'],sha256_pcm_f32le=audio['sha256_pcm_f32le'],
            sha256_m4a_temporal=ficha['sha256'],resumen=resumen,silencios_68dB_30ms=silencios)
        guardar(carpeta/'Ensayo_Sincronia.json',informe)
        print(resumen)
        assert not silencios,silencios
        assert resumen['pico_dBTP']<=0 and resumen['LUFS']<-8,resumen

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('origen',type=Path,help='El vídeo o, con --ensayo, la carpeta de la mezcla.')
    p.add_argument('--ensayo',action='store_true',help='Comprobar un AAC temporal a partir de la mezcla de Web Audio.')
    limitar()
    op=p.parse_args()
    if op.ensayo:ensayar(op.origen)
    else:contrastar(op.origen)
