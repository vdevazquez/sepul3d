"""Render continuo de Three.js a MP4. El avance se calcula a 60 Hz en ambos modos."""
from pathlib import Path
import base64, json, sys, subprocess, hashlib
from resena import abrir,sync_playwright,base
temporal=base/'tmp'
temporal.mkdir(exist_ok=True)
archivo=temporal/'cine.html'
script=r"""
 const {buildSync}=require('../../PrototipoWeb/node_modules/esbuild')
 const result=buildSync({entryPoints:['cine.mjs'],bundle:true,write:false,format:'iife',target:'es2022',minify:true})
 require('node:fs').writeFileSync('tmp/cine.html','<!doctype html><meta charset="utf-8"><style>body{margin:0}</style><body><script>'+result.outputFiles[0].text.replaceAll('</script','<\\/script')+'</script>')
 """
subprocess.run(['node','-e',script],cwd=base,check=True)
video=base/'Montura.mp4'
muestra=len(sys.argv)>1
tomas=temporal/('tomas_'+hashlib.sha256(archivo.read_bytes()).hexdigest()[:16])
tomas.mkdir(exist_ok=True)
completo=tomas/'rodaje.mp4'
control={'ancho':1280,'alto':720,'tics_por_segundo':60,'fps':30,'fotogramas':[]}
def lanzar():
 return subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','1',
  '-f','image2pipe','-vcodec','mjpeg','-framerate','30','-i','-','-filter_threads','1',
  '-an','-vcodec','libx264','-threads','1','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',
  '-movflags','+faststart',str(completo)],stdin=subprocess.PIPE)
with sync_playwright() as pw:
 b,p=abrir(pw,1280,720,game=archivo)
 p.wait_for_function('window.rodaje!==undefined',timeout=140000)
 n=p.evaluate('rodaje.N')
 proceso=None if muestra else lanzar()
 try:
  for k in (map(int,sys.argv[1:]) if muestra else range(n)):
   jpg=tomas/f'{k:04}.jpg'
   registro=tomas/f'{k:04}.json'
   if not muestra and jpg.exists() and registro.exists():
    toma={'r':json.loads(registro.read_text())}
    foto=jpg.read_bytes()
   else:
    toma=p.evaluate('k=>rodaje.cuadro(k)',k)
    foto=base64.b64decode(toma['imagen'])
    if not muestra:
     jpg.write_bytes(foto)
     tmp=registro.with_suffix('.tmp')
     tmp.write_text(json.dumps(toma['r']))
     tmp.replace(registro)
   if muestra:(temporal/f'cine_{k:03}.jpg').write_bytes(foto)
   else:proceso.stdin.write(foto)
   control['fotogramas'].append(toma['r'])
   if muestra or k%36==0:print(k,toma['r']['estado'],flush=True)
 finally:
  b.close()
  if proceso:
   proceso.stdin.close()
   assert proceso.wait()==0
if not muestra:
 assert len(control['fotogramas'])==n
 assert all(f['k']==i for i,f in enumerate(control['fotogramas']))
 completo.replace(video)
 control['sha256']=hashlib.sha256(video.read_bytes()).hexdigest()
 control['duracion']=n/30
 control['bytes']=video.stat().st_size
 (base/'Rodaje.json').write_text(json.dumps(control,ensure_ascii=False,separators=(',',':'))+'\n')
 print(control['duracion'],control['sha256'],control['bytes'])
