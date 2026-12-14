"""Grabar una decisión sin modificar el tiempo, las reglas o el render del juego.
Captura CDP de Chrome y copia del canal de salida de WebAudio. La cinta real puede presentar tirones.
"""
from browser import *
import base64, tempfile, subprocess, hashlib
from statistics import median
out=BASE/'Video';out.mkdir(exist_ok=True)
scratch=Path(tempfile.mkdtemp(prefix='sepulveda_'))
snapshots=[]; checkpoints=[]; errors=[]
with sync_playwright() as pw:
 game=os.getenv('JUEGO','Jugar.html')
 b,a=abrir(pw,1152,648,qs='',game=game)
 a.set_default_timeout(70000)
 a.on('pageerror',lambda error: errors.append(str(error)))
 # Configuración de usuario de escritorio, perfil ligero. Carga real de la copia 06 desde la interfaz.
 a.locator('#load').wait_for(state='hidden')
 assert a.evaluate("typeof window.game==='undefined'")
 assert 'Ensayo' in a.locator('#tech').text_content()
 a.keyboard.press('h')
 a.locator('[data-id="scale"]').evaluate('e=>{e.value="0.75";e.dispatchEvent(new Event("change"))}')
 path=next((BASE/'Mision'/'Partidas').glob('06*json'))
 with a.expect_file_chooser(timeout=12000) as choose:
  a.locator('#sheet button').filter(has_text='Importar JSON').click()
 choose.value.set_files(str(path))
 a.wait_for_function('()=>JSON.parse(localStorage.getItem("sepulveda.v2.auto")).s.pacto')
 a.reload()
 a.locator('#load').wait_for(state='hidden')
 # Duplicar el audio enviado a los altavoces en un stream grabable, sin modificar la mezcla.
 a.evaluate("""()=>{
 const send=AudioNode.prototype.connect
 window.logAudio={bits:[],start:0}
 AudioNode.prototype.connect=function(node,...args){
   if(node===this.context.destination&&!logAudio.media){
     const track=this.context.createMediaStreamDestination()
     send.call(this,track)
     const media=logAudio.media=new MediaRecorder(track.stream,{mimeType:"audio/webm;codecs=opus"})
     media.ondataavailable=e=>logAudio.bits.push(e.data)
     media.onstart=()=>logAudio.start=Date.now()/1000
     media.start(350)
   }
   return send.call(this,node,...args)
 }
 }""")
 a.wait_for_function('()=>!document.querySelector("#prompt").hidden')
 cdp=a.context.new_cdp_session(a)
 def capture(v):
  ts=v['metadata']['timestamp']
  cdp.send('Page.screencastFrameAck',{'sessionId':v['sessionId']})
  name='img_%06d.jpg'%len(snapshots)
  (scratch/name).write_bytes(base64.b64decode(v['data']))
  snapshots.append((name,ts))
 cdp.on('Page.screencastFrame',capture)
 def mark(note):
  data=a.evaluate('''()=>({ts:Date.now()/1000,prompt:document.querySelector('#prompt').innerText,dialogo:document.querySelector('#sheet').innerText,estado:JSON.parse(localStorage.getItem('sepulveda.v2.auto')).s})''')
  checkpoints.append((note,data));print(note,len(snapshots),data['prompt'],data['dialogo'][:140],flush=True)
 a.keyboard.press('ShiftLeft')
 a.wait_for_function('()=>logAudio.start>0')
 a.wait_for_function("()=>document.querySelector('#message').hidden")
 a.wait_for_timeout(450)
 cdp.send('Page.startScreencast',dict(format='jpeg',quality=92,everyNthFrame=1))
 a.wait_for_function("()=>document.querySelector('#message').hidden")
 a.wait_for_timeout(1800);mark('S2 en la mula')
 a.keyboard.press('e')
 a.locator('#sheet').wait_for()
 if '¿Qué buscas?' in a.locator('#sheet').inner_text():a.locator('#sheet button').filter(has_text='Inés').first.click()
 mark('Elegir entrega')
 btn=a.locator('#sheet button').filter(has_text='Entregar el saco de la derecha')
 btn.scroll_into_view_if_needed();btn.hover();a.wait_for_timeout(4200)
 btn.click()
 mark('Descargar el saco derecho')
 a.wait_for_function('()=>JSON.parse(localStorage.getItem("sepulveda.v2.auto")).s.resolucion==="privada"',timeout=120000)
 a.wait_for_timeout(4200);mark('Dos sacos en el horno')
 a.keyboard.press('e')
 a.locator('#sheet').wait_for()
 if '¿Qué buscas?' in a.locator('#sheet').inner_text():a.locator('#sheet button').filter(has_text='Inés').first.click()
 assert '12 hogazas' in a.locator('#sheet').inner_text()
 mark('Inés al día siguiente')
 a.wait_for_timeout(4300)
 a.keyboard.press('Escape')
 a.wait_for_timeout(1000)
 a.keyboard.down('s');a.wait_for_timeout(1100);a.keyboard.up('s')
 a.wait_for_timeout(1200)
 a.keyboard.press('j');a.wait_for_timeout(3000);mark('Cuaderno de Elvira')
 a.locator('#sheet').evaluate('e=>e.scrollBy({top:e.scrollHeight,behavior:"smooth"})')
 a.wait_for_timeout(2600)
 a.keyboard.press('Escape')
 a.wait_for_timeout(1000)
 cdp.send('Page.stopScreencast')
 recording=a.evaluate("""async()=>{
  if(!logAudio.media)return null
  const stop=new Promise(r=>logAudio.media.onstop=r)
  logAudio.media.stop();await stop
  return await new Promise(r=>{const f=new FileReader()
    f.onload=()=>r([logAudio.start,f.result.split(',')[1]])
    f.readAsDataURL(new Blob(logAudio.bits))
  })
 }""")
 a.reload()
 a.locator('#load').wait_for(state='hidden')
 mark('Comprobación fuera de cinta tras recargar')
 end=checkpoints[-1][1]['estado']
 assert end['sacos']=={'S1':'horno','S2':'horno'} and end['deuda']['elvira']==1 and end['dia']==2
 assert len(snapshots)>15 and not errors,errors
 version=b.version;b.close()
start=snapshots[0][1]
sequence=[]
for i,(name,ts) in enumerate(snapshots):
 sequence.append("file '"+name+"'")
 if i+1<len(snapshots):sequence.append('duration %.6f'%max(.001,snapshots[i+1][1]-ts))
(scratch/'secuencia.txt').write_text('\n'.join(sequence)+'\n')
args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i','secuencia.txt']
if recording:
 offset=recording[0]-start
 (scratch/'sonido.webm').write_bytes(base64.b64decode(recording[1]))
 args+=['-itsoffset',str(round(offset,4)),'-i','sonido.webm','-af','aresample=48000:async=1000:first_pts=0','-c:a','aac','-b:a','112k']
dest=out/'La_descarga.mp4'
args+=['-c:v','libx264','-vf','fps=25','-pix_fmt','yuv420p','-crf','18','-threads','3','-movflags','+faststart','-t','%.4f'%(snapshots[-1][1]-start),str(dest)]
subprocess.run(args,check=True,cwd=scratch)
report={'juego_sha256':hashlib.sha256((BASE.parent/'PrototipoWeb'/game).read_bytes()).hexdigest(),'metodo':'Captura continua de pantalla por CDP. Navegador normal, sin qa. Entrada mediante teclado y clic. Sin ralentizar ni acelerar. Reloj de presentación del navegador. La salida a 25 Hz repite el último cuadro cada vez que el equipo no entrega uno nuevo.','navegador':version,'vista':[1152,648],'escala':.75,'inicio':'Copia 06 importada por Ajustes, página recargada. Antes de la primera imagen, Mayús habilita el sonido sin mover al personaje.','instantes_recibidos':[round(t-start,4) for n,t in snapshots],'audio_offset':round(offset,4) if recording else None,'eventos':[{'punto':n,'t':round(d['ts']-start,3),'dialogo':d['dialogo'],'estado':d['estado']} for n,d in checkpoints],'errores':errors,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()}
(out/'La_descarga.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
print(dest.stat().st_size,len(snapshots),snapshots[-1][1]-start,report['audio_offset'])
