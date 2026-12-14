"""Una sola partida desde 06. Captura los cuadros de Chromium con interfaz y mezcla de Web Audio."""
from browser import BASE,abrir,sync_playwright
from toma import sha,validar,orden,audio,HZ
from pathlib import Path
import sys,os,time,hashlib,subprocess,tempfile,json,zipfile,base64,re
fuente=Path(sys.argv[1]).resolve()
borrador='--prueba' in sys.argv
fps=30
ancho,alto=1152,648
salida=BASE/'Video'
tmp=Path(tempfile.mkdtemp(prefix='PruebaAlba_' if borrador else 'TomaAlba_'))
html=tmp/'Jugar.html'
if fuente.suffix=='.zip':
 with zipfile.ZipFile(fuente) as z:
  assert not z.testzip()
  html.write_bytes(z.read('Jugar.html'))
  nombre=next(n for n in z.namelist() if n.startswith('Partidas/06'))
  partida=tmp/Path(nombre).name
  partida.write_bytes(z.read(nombre))
else:
 html.write_bytes(fuente.read_bytes())
 partida=next((BASE/'Mision/Partidas').glob('06*.json'))
pruebas={'toma':'Segundo saco · Plaza del Trigo','fuente':fuente.name,'sha256_fuente':sha(fuente),'juego':sha(html),
         'partida':sha(partida),'sonido':sha(BASE/'AudioToma.js'),'fps_salida':fps,'Hz_simulacion':60,
         'modo':'Paso fijo de 1/60 s en el juego web. Teclado, puntero y archivo 06. Salida de Chromium cada dos pasos. Incluye los intervalos reales de pausa en el diálogo. Sonido original con reloj de Web Audio ajustado a la misma escala. Sin doblaje, interpolación ni cortes. No es una medición de rendimiento.',
         'ancho':ancho,'alto':alto,'prueba':borrador,'entradas':[],'eventos':[],'errores':[]}
def guardar():
 (tmp/'El_segundo_saco.json').write_text(json.dumps(pruebas,ensure_ascii=False,indent=2)+'\n')
def clave(a,n,m):
 marca=a.evaluate("""()=>{const {w,stage,menu}=game,s=w.data.s
 return {menu,dia:s.dia,minuto:s.minuto,revision:s.revision,sacos:s.sacos,estado:s.resolucion,
         deuda:s.deuda,cola:w.state.cola,pan:w.state.pan,
         mensaje:document.getElementById('message').hidden?'':document.getElementById('message').textContent,
         panel:document.getElementById('sheet').innerText,porte:stage.porte?.duracion??null}
 }""")
 pruebas['eventos'].append(dict(cuadro=n,segundo=n/fps,nombre=m,**marca))
 print(m,round(n/fps,4),marca['menu'],marca['sacos'],marca['estado'],marca['pan'],flush=True)
 guardar()
 return marca
print(tmp,flush=True)
with sync_playwright() as pw:
 b,a=abrir(pw,ancho,alto,game=html)
 a.set_default_timeout(120000)
 a.on('pageerror',lambda e:pruebas['errores'].append(str(e)))
 a.wait_for_function('game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=200000)
 a.evaluate((BASE/'AudioToma.js').read_text(),dict(segundos=55,hz=HZ))
 pruebas['cromo']=b.version
 pruebas['modelos']=a.evaluate('game.totalModelos')
 # La importación se realiza antes del inicio. Para la cinta se vuelve al estado
 # recién cargado sin la notificación de importación, igual que al abrir el juego.
 a.keyboard.press('h')
 with a.expect_file_chooser(timeout=30000) as elegir:
  a.locator('#sheet button').filter(has_text='Importar JSON').click()
 elegir.value.set_files(str(partida))
 a.wait_for_function('!game.menu&&game.w.data.s.pacto&&game.w.data.s.sacos.S2==="mula"')
 a.evaluate("""()=>{
  const {w}=game
  game.resume(game.read('auto'))
  document.querySelector('#message').hidden=true
  window.tomaN=0
  window.actualizarToma=(destino)=>{
   let dt=destino-tomaN
   while(tomaN<destino){
    tiempoAudio=tomaN/60
    const u=game.input(1/60)
    game.tick(1/60,u)
    if(!game.menu)game.w.camera(1/60,game.opt.eye,game.opt.gentle)
    tomaN++
   }
   tiempoAudio=tomaN/60
   return {dia:game.w.data.s.dia,menu:game.menu,porte:!!game.stage.porte,estado:game.w.data.s.resolucion}
  }
 }""")
 cdp=a.context.new_cdp_session(a)
 def boton(patron):
  return a.locator('#sheet button').filter(has_text=patron).first
 def click(texto):
  boton(texto).click()
  pruebas['entradas'].append([n,'clic',texto])
 def tecla(k,accion='press'):
  getattr(a.keyboard,accion)(k)
  pruebas['entradas'].append([n,accion,k])
 def abrir():
  tecla('e')
  if a.evaluate('game.menu')=='pick':click('Inés')
  assert a.evaluate("game.menu==='talk'")
 semilla=clave(a,0,'Antes de decidir')
 assert semilla['dia']==1 and semilla['sacos']==dict(S1='horno',S2='mula')
 n=0
 inicio=time.monotonic()
 porte=None
 fin=None
 extremo=1550
 movimiento=[]
 diferentes=set()
 film=hashlib.sha256()
 while n<extremo:
  estado=a.evaluate('k=>actualizarToma(k)',n*2)
  menu=estado['menu']
  if fin==None and estado['dia']==2:
   fin=n
   extremo=fin+615
   r=clave(a,n,'Segundo saco recibido. Amanece')
   assert r['estado']=='privada' and r['sacos']==dict(S1='horno',S2='horno') and r['pan']==12
   assert not estado['porte']
  if n==60:
   abrir()
   boton('Entregar el saco de la derecha').scroll_into_view_if_needed()
   clave(a,n,'Inés ofrece la descarga')
  if n==135:
   boton('Entregar el saco de la derecha').hover()
   pruebas['entradas'].append([n,'señalar','Entregar el saco de la derecha'])
  if n==216:
   click('Entregar el saco de la derecha')
   r=clave(a,n,'Se inicia el traslado')
   assert 3<r['porte']<14
   porte=n
  if fin is not None:
   m=n-fin
   if m==168:
    abrir()
    assert '12 hogazas' in clave(a,n,'La oferta de Inés al día siguiente')['panel']
   if m==320:tecla('Escape')
   if m==335:tecla('s','down')
   if m==373:tecla('s','up')
   if m==418:
    tecla('j')
    assert clave(a,n,'Cuaderno de Elvira')['menu']=='book'
   if 490<=m<=540:
    a.evaluate('f=>{const s=document.querySelector("#sheet");s.scrollTop=(s.scrollHeight-s.clientHeight)*.74*f}',(m-490)/50)
   if m==542:clave(a,n,'Las cuentas y la deuda')
   if m==570:tecla('Escape')
  pause=a.evaluate('game.menu')
  # Al abrir o cerrar un panel el juego pinta el nuevo cuadro. Durante una pausa
  # mantiene el mismo canvas, con las opciones de diálogo encima.
  foto=not borrador or n%30==0 or n in (60,135,216,fin) or fin is not None and n-fin in [1,168,320,335,373,418,542,570,614]
  if foto:
   if not pause or pause!=menu or n==0:
    a.evaluate('dt=>game.draw(dt,true)',1/fps)
   respuesta=cdp.send('Page.captureScreenshot',dict(format='jpeg',quality=93,fromSurface=True))
   jpg=base64.b64decode(respuesta['data'],validate=True)
   assert jpg[:2]==b'\xff\xd8'
   (tmp/f'f{n:06}.jpg').write_bytes(jpg)
   h=hashlib.sha256(jpg).hexdigest()
   diferentes.add(h)
   if porte is not None and fin is None:movimiento.append(h)
   film.update(jpg)
  if (n+1)%150==0:print(n+1,round(time.monotonic()-inicio,1),'s de captura',flush=True)
  assert not pruebas['errores']
  n+=1
 assert fin and porte and estado['estado']=='privada'
 clave(a,n,'Fin de la toma')
 pruebas.update(traslado_cuadros=fin-porte,traslado_distintos=len(set(movimiento)),cuadros=n,
   cuadros_distintos=len(diferentes),sha256_jpeg_concatenados=film.hexdigest(),duracion_video_s=n/fps)
 if not borrador:assert len(set(movimiento))>(fin-porte)*.98
 guardar()
 pruebas['audio']=audio(a,n*HZ//fps,tmp/'audio.f32le')
 al_entregar=a.evaluate("game.read('auto')")
 assert al_entregar['s']['resolucion']=='privada' and al_entregar['s']['sacos']['S2']=='horno'
 # pagehide escribe el estado del último cuadro. El reloj y la posición
 # han avanzado desde el autoguardado del diálogo.
 antes=a.evaluate('JSON.parse(JSON.stringify(game.w.data))')
 pruebas['minuto_al_entregar']=al_entregar['s']['minuto']
 pruebas['minuto_al_salir']=antes['s']['minuto']
 a.reload()
 a.wait_for_function('!!window.game',timeout=180000)
 assert antes==a.evaluate("game.read('auto')")
 a.evaluate("game.resume(game.read('auto'))")
 despues=a.evaluate('game.w.data.s')
 assert antes['s']==despues,{k:(v,despues.get(k)) for k,v in antes['s'].items() if v!=despues.get(k)}
 pruebas['recarga_verificada']=True
 b.close()
guardar()
if borrador:
 print('Ensayo de controles finalizado',tmp,flush=True)
 raise SystemExit
f=tmp/'El_segundo_saco.mp4'
cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-filter_threads','2','-framerate',str(fps),'-start_number','0','-i','f%06d.jpg',
 '-f','f32le','-ar',str(HZ),'-ac','2','-i','audio.f32le','-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','medium','-crf','17','-threads','2',
 '-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
 '-c:a','aac','-b:a','160k','-movflags','+faststart',f.name]
subprocess.run(cmd,cwd=tmp,check=True)
pruebas['ffprobe']=validar(f,ancho,alto,fps,n)
pruebas['sha256']=sha(f)
pruebas['bytes']=f.stat().st_size
p=subprocess.run(['ffmpeg','-v','info','-i',str(f),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True,text=True).stderr
pruebas['nivel']=p.split('Summary:')[-1].strip()
guardar()
for q in (f,f.with_suffix('.json')):(salida/q.name).write_bytes(q.read_bytes())
print(f,pruebas['bytes'],pruebas['nivel'])
