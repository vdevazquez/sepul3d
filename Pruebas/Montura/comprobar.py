"""Contraste de entregables y evidencias sin arrancar el motor 3D."""
from pathlib import Path
import hashlib,json,zipfile,math,sys,struct,shutil,subprocess
D=Path(__file__).resolve().parent
A=D.parents[1]/'Arte/Montura'
def leer(p):return json.loads((D/p).read_text())
def firma(datos):return hashlib.sha256(datos).hexdigest()
def sha(p):return firma(p.read_bytes())
def grabar(p,datos):(D/p).write_text(json.dumps(datos,indent=2,ensure_ascii=False)+'\n')
def confrontar(f):
 a,b=D/'Recorrido.json',Path(f)
 x,y=leer(a),leer(b)
 n=x.pop('indexadas');m=y.pop('indexadas')
 assert x==y,'Difieren las trayectorias o los controles de la calle'
 return {'partida':sha(a),'relectura':sha(b),'escenas_identicas':len(x['escenas']),
         'caras':x['caras'],'indexadas_al_grabar':n,'indexadas_al_repetir':m}
if len(sys.argv)>1:
 r=confrontar(sys.argv[1]);print(r)
 if '--guardar'in sys.argv:grabar('Relectura.json',r)
html=sha(A/'Montar.html')
datos=leer('Descarga.json')
paquete=A/datos['archivo']
assert sha(paquete)==datos['sha256']and paquete.stat().st_size==datos['bytes']<10*1024**2
with zipfile.ZipFile(paquete)as z:
 assert set(z.namelist())==set(x['nombre']for x in datos['archivos'])
 for item in datos['archivos']:
  b=z.read(item['nombre']);assert len(b)==item['bytes']and firma(b)==item['sha256']
  if item['nombre']=='Montar.html':assert html==firma(b)
fuentes,rec=leer('Fuentes_web.json'),leer('Recuperacion.json')
calle=leer('Recorrido.json')
assert rec['pagina']==fuentes['sha256']==html
assert sum(m['bytes']for m in rec['modelos'])==rec['bytes']
idx={m['nombre']:m['sha256']for m in rec['modelos']}
assert len(idx)==40
assert idx=={m['nombre']:m['sha256']for m in fuentes['modelos']}
assert idx=={m['archivo']:m['sha256']for m in calle['edificios']}
print('Archivo autónomo y 40 modelos. SHA-256',html)
for f,d,inicial in [('Capturas.json',D/'Vistas',False),('Vistas/Progreso/Capturas.json',D/'Vistas/Progreso',True)]:
 q=leer(f); assert not q['errores']
 if not inicial:assert q['html']==html and len(q['capturas'])==15 and q['pausa']
 for i in q['capturas']:
  p=d/i['nombre']
  if inicial and not i['conservada']:continue
  assert sha(p)==i['sha256'],i['nombre']
c=leer('Contacto.json');v=leer('Volumen.json')
assert len(c['maniobras'])==9 and len(c['aires'])==6
for a in c['aires']:
 assert a['tics']==sum(a['apoyos'])==480
 assert a['deriva']<1e-6 and a['maximo_agarre']<1e-6 and a['maximo_estribo']<1e-6
 if a['id']=='Trote':assert set(a['parejas'])=={'03','12','vuelo'}
for k in ['tronco','cruce','sentada','asiento']:
 assert all(o['separacion']>=0 for o in v[k].values())
lectura=leer('Relectura.json');assert lectura['partida']==sha(D/'Recorrido.json')
assert len(calle['escenas'])==lectura['escenas_identicas']==7
for s in calle['escenas']:
 for k in ['cruces_modelos','cabeza_tapada_por_arquitectura','cabeza_fuera','punto_tapado','sin_apoyos_bajo_1_6']:assert not s[k],(s['nombre'],k,s[k])
 barrera=s['ultima_barrera']
 if s['nombre']in ['Ida','Vuelta','Trote']:assert barrera['tipo']=='altura' and barrera['disponible']<barrera['necesario']
 if s['nombre']=='Estrecho':assert barrera['tipo']=='anchura'
print('Apoyo, volumen, cámara y recorridos.',sum(s['tics']for s in calle['escenas']),'pasos del simulador')
ctrl=leer('Control_GLB.json');b=leer('Blender.json');poses=leer(A/'Poses.json')
datos=(A/'Castana.glb').read_bytes()
assert firma(datos)==ctrl['sha256']==poses['glb']['sha256']==b['sha256']
magia,ver,largo,n,tipo=struct.unpack('<4sIII4s',datos[:20])
assert magia==b'glTF' and ver==2 and largo==len(datos) and tipo==b'JSON'
g=json.loads(datos[20:20+n]);j=g['skins'][0]['joints']
assert len(j)==len(poses['referencia'])==ctrl['articulaciones']==b['huesos']==84
assert [g['nodes'][i]['name']for i in j]==[h['nombre']for h in poses['referencia']]
assert [x['name']for x in g['animations']]==[x['nombre']for x in poses['clips']]
assert ctrl['vertices']==b['vertices']==18973 and ctrl['triangulos']==b['caras']==33482
assert b['maximo_m']<2e-6 and sum(len(z['cajas'])for z in b['controles'])==55
assert len(ctrl['clips'])==len(poses['clips'])==11
for c,x in zip(ctrl['clips'],poses['clips']):
 assert x['nombre']==c['nombre']and len(x['claves'])==c['claves']
 assert c['agarre_intermedio']<.0021 and c['apoyo_intermedio']<.00084
 for q in x['claves']:
  assert len(q['raiz'])==4 and len(q['filas'])==len(x['indices'])
  for f in q['filas']:assert len(f)==7 and abs(math.hypot(*f[3:])-1)<1e-5 and all(math.isfinite(n)for n in f)
print('GLB, poses y 55 comparaciones en Blender')
r=leer('Rodaje.json');vid=D/'Montura.mp4'
assert sha(vid)==r['sha256'] and vid.stat().st_size==r['bytes']
assert len(r['fotogramas'])==r['fps']*r['duracion']==636
if shutil.which('ffprobe'):
 info=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-of','json','-show_streams',str(vid)]))
 assert len(info['streams'])==1
 s=info['streams'][0]
 assert s['width']==r['ancho']and s['height']==r['alto']and int(s['nb_frames'])==636 and s['codec_name']=='h264'
print('Vídeo verificado.',r['duracion'],'s')
