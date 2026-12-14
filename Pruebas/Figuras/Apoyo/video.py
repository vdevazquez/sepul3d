"""Reproduce cuadro por cuadro tres pruebas del visor, con pausas de lectura."""
from pathlib import Path
import json,sys,subprocess,hashlib,time
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
from browser import abrir,sync_playwright
archivo=D/'La_pisada.mp4'
fuente=D/'Comparar.html'
fps=20
w,h=1440,900
tomas=[
    ('retroceso','Invertir el sentido',100,132,164,37,120,
     'El pie derecho deja de resbalar al invertir las teclas.',
     'El deslizamiento del pie derecho pasa de 222,6 mm a 0,0 mm en este cuadro.'),
    ('giro','Media vuelta',204,236,268,37,135,
     'Al girar en plena cuesta, Elvira recoge una bota y mantiene la otra apoyada.',
     'El pie izquierdo permanece apoyado. El solape medido de las botas baja de 23,4 mm a 0,0 mm.'),
    ('carrera','Carrera de ensayo',892,920,956,37,145,
     'Carrera sintética a 4,20 m/s por el eje, sin colisiones ni el límite del juego.',
     'En este cuadro de la carrera sintética, el giro de la bota pasa de 25,3° a 8,1°.')
]
lectura=json.loads((D/'navegador.json').read_text(encoding='utf-8'))['tomas']
solape=json.loads((D/'control.json').read_text(encoding='utf-8'))['casos']['retroceso_andar_60']['medidas']['botaEnBota_mm']
assert round(solape['max'],1)==23.4 and round(solape['t']*60)==237
assert round(lectura['retroceso']['planos'][0]['desliz'],1)==222.6
assert [round(x['angulo'],1) for x in lectura['carrera']['planos']]==[25.3,8.1]
inicio=time.monotonic()
datos=[]
total=0
with sync_playwright() as p:
    browser,page=abrir(p,width=w,height=h,game=str(fuente),qs='')
    fallos=[]
    page.on('pageerror',lambda err:fallos.append(str(err)))
    page.wait_for_function('typeof window.avanzar==="function"',timeout=10000)
    page.add_style_tag(content="""
        #controles,header label{display:none}
        #teclas{color:#8e4024;font-size:16px;font-weight:650;flex-shrink:0}
        #lectura{margin-top:7px;line-height:1.35;font-size:18px}
        #explica{font-family:Georgia,serif;font-size:22px}
        #datos{font-size:18px}
        #leyenda{font-size:16px}
        #cred{font-size:11.5px}
        .ficha{font-size:17px}
        .ficha strong{font-size:20px}
        #toma{font:normal 30px Georgia,serif;color:#f4cd8b}
    """)
    page.evaluate("""() => {
        document.querySelector('header').insertAdjacentHTML('beforeend','<div id="toma"></div>');
        document.getElementById('teclas').textContent='Cámara lenta · ×⅓';
    }""")
    proceso=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','image2pipe',
        '-framerate',str(fps),'-vcodec','mjpeg','-i','-','-an','-vcodec','libx264','-preset','veryfast','-crf','16',
        '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-vf','scale=out_color_matrix=bt709:out_range=tv','-threads','2','-movflags','+faststart',
        '-metadata','title=Sepúlveda · La pisada en El Salvador',str(archivo)],stdin=subprocess.PIPE)
    try:
        for orden,(id,titulo,a,clave,b,retener,zoom,texto,pausa) in enumerate(tomas,1):
            page.evaluate("""([id,a,titulo,zoom])=>{
                window.prueba(id,a);
                document.getElementById('toma').textContent=titulo;
                document.querySelector('canvas').dispatchEvent(new WheelEvent('wheel',{deltaY:zoom}));
            }""",[id,a,f'{orden} / 3  ·  '+titulo,zoom])
            secuencia={'id':id,'inicio_s':total/fps,'primero':a,'ultimo':b,'pausa':clave,'texto':pausa}
            for i in range(a,b+1):
                q=page.evaluate("""([i,pausa,texto])=>{
                    const r=window.avanzar(i);
                    document.getElementById('explica').textContent=texto;
                    document.getElementById('teclas').textContent=(pausa?'Pausa':'Cámara lenta · ×⅓')+'  ·  Cuadro '+i;
                    return r;
                }""",[i,i==clave,pausa if i==clave else texto])
                assert q['id']==id and q['i']==i
                if i==clave:
                    assert q==lectura[id],q
                    secuencia['pausa_s']=total/fps
                imagen=page.screenshot(type='jpeg',quality=96)
                rep=retener+1 if i==clave else 1
                for _ in range(rep):proceso.stdin.write(imagen)
                total+=rep
            datos.append(secuencia)
            print(id,total,round(time.monotonic()-inicio,1),flush=True)
    finally:
        proceso.stdin.close()
        resultado=proceso.wait()
        browser.close()
    assert resultado==0 and not fallos,fallos
s=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v','-of','json',
    '-show_entries','stream=codec_name,width,height,nb_read_frames,pix_fmt,duration,avg_frame_rate',str(archivo)]))['streams'][0]
assert [s['width'],s['height'],int(s['nb_read_frames'])]==[w,h,total] and abs(float(s['duration'])-total/fps)<.001
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
res={'fuente':fuente.name,'sha256_fuente':sha(fuente),'archivo':archivo.name,'sha256_video':sha(archivo),'salida':s,
     'metodo':'Cuadros de Three.js a 60 Hz en Chromium. Reproducción a un tercio de velocidad con una pausa de 1,9 s por toma. Sin pista de audio.','tomas':datos}
(D/'video.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(s)
