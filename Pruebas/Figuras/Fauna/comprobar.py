"""Escucha y controles independientes con Chromium sin tarjeta de sonido."""
from pathlib import Path
import base64,hashlib,json,math,os,subprocess,tempfile,wave
import numpy as np
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
def db(x):return None if x<=0 else round(20*math.log10(float(x)),3)
def rms(a):return float(np.sqrt(np.mean(a*a)))
def grabar(nombre,pcm,hz):
    with wave.open(str(d/(nombre+'.wav')),'wb') as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(hz);f.writeframes(pcm)
with tempfile.TemporaryDirectory() as temporal,sync_playwright() as pw:
    js=Path(temporal)/'banco.js'
    subprocess.run(['node',d/'preparar.mjs',js],check=True)
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--disable-gpu','--disable-dev-shm-usage'])
    page=b.new_page()
    errores=[]
    page.on('pageerror',lambda e: errores.append(str(e)))
    page.set_content('<title>Fauna · síntesis sin dispositivo</title><button onclick="window.resultado=directo()">Oír</button>')
    page.add_script_tag(path=str(js));assert not errores,errores
    page.locator('button').click();directo=page.evaluate('()=>window.resultado')
    controles={};audio={}
    def probar(caso,nombre=None,**args):
        r=page.evaluate('q=>ensayo(q)',dict(nombre=nombre or caso,**args))
        pcm=base64.b64decode(r.pop('pcm'))
        a=np.frombuffer(pcm,'<i2').reshape(-1,2).astype(float)/32767
        assert len(a)==r['hz']*r['segundos'] and r['pico']<=1
        r.update(sha256PCM=hashlib.sha256(pcm).hexdigest(),pico_dBFS=db(r['pico']),rms_dBFS=db(r['rms']),canales_dBFS=[db(rms(a[:,i])) for i in [0,1]])
        controles[caso]=r
        audio[caso]=a
        print(caso,r['pico_dBFS'],r['rms_dBFS'],[q['motivo'] for q in r['eventos']],flush=True)
        return pcm
    for caso in ['cerca','medio','lejos','fuera','muro','noche','izquierda','derecha','girar','reunidas','interior','apagado','interrumpir','entrar']:
        probar(caso)
    probar('reposo',segundos=9)
    for caso in ['cargada','vacia']:probar(caso,segundos=31)
    voces=probar('voces','mision',segundos=18)
    par=probar('repeticion','mision',segundos=18)
    assert voces==par
    mezcla=probar('mezcla','mision',segundos=18,mezcla=True)
    probar('otraMezcla','mision',segundos=18,mezcla=True)
    probar('sinFauna','mision',segundos=18,mezcla=True,base=True)
    probar('a48k','mision',segundos=18,hz=48000,mezcla=True)
    assert not errores,errores
    b.close()
assert all(controles[q]['pico']==0 and controles[q]['eventos']==[] for q in ['apagado','reunidas','interior','fuera'])
assert controles['cerca']['rms']>controles['medio']['rms']>controles['lejos']['rms']>0
assert .53<controles['noche']['rms']/controles['cerca']['rms']<.60
assert controles['muro']['rms']<.32*controles['medio']['rms'] and not controles['muro']['eventos'][0]['visible']
assert np.allclose(audio['izquierda'],audio['derecha'][:,::-1],atol=.00005)
assert rms(audio['izquierda'][:,0])>3*rms(audio['izquierda'][:,1])
giro=audio['girar']
assert rms(giro[0:24500,0])>rms(giro[0:24500,1])
assert rms(giro[33000:,0])<rms(giro[33000:,1])
for k in ['interrumpir','entrar']:
    assert rms(audio[k][:27000])>0 and rms(audio[k][31500:])==0,k
assert [e['motivo'] for e in controles['reposo']['eventos']]==['reposo']
assert all(e['motivo']=='marcha' for k in ['vacia','cargada'] for e in controles[k]['eventos'])
assert len(controles['cargada']['eventos'])>len(controles['vacia']['eventos'])
assert [e['motivo'] for e in controles['voces']['eventos']]==['cargar','cargar','descargar','ramal','buscar','buscar','buscar']
assert [e['id'] for e in controles['voces']['eventos'][-3:]]==['oveja1','oveja2','oveja3']
for k in ['voces','mezcla','a48k']:
    ev=controles[k]['eventos']
    assert all(x['fin']<y['inicio'] for x,y in zip(ev,ev[1:]))
    assert len(ev)==7
    assert controles[k]['pico_dBFS']<-.5
diferencia=audio['mezcla']-audio['sinFauna']
nivel=db(rms(diferencia)/rms(audio['sinFauna']))
assert nivel<-8
delta=np.abs(audio['mezcla']-audio['otraMezcla'])*32767
diferencia=int(round(delta.max()))
assert diferencia<=1,('Diferencia entre repeticiones',diferencia)
grabar('Voces',voces,24000);grabar('Mezcla',mezcla,24000)
partidas={p.stem:hashlib.sha256(p.read_bytes()).hexdigest() for p in (d.parents[1]/'Mision/Partidas').glob('0[56]_*.json')}
assert len(partidas)==2
informe={'navegador':b.version,'partidas':partidas,'directo':directo,'diferenciaMaximaMezclaPCM16':diferencia,'formato':'PCM estéreo de 16 bits','diferenciaMezclaRespectoBase_dB':nivel,'errores':errores,'casos':controles}
(d/'ensayo.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n')
print(f'Controlados {len(controles)} casos. Diferencia de mezcla a {nivel} dB respecto de la base.')
