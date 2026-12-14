"""Jugar desde el ZIP entregable, sin usar datos de la carpeta de taller."""
from browser import abrir,sync_playwright,BASE
import sys,tempfile,json,zipfile,hashlib
from pathlib import Path
src=Path(sys.argv[1])
out=BASE/'Revision'/'Montura'
out.mkdir(parents=True,exist_ok=True)
datos={'archivo':src.name,'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'serie':[],'errores':[]}
def guardar():
 (out/'Control.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n')
with tempfile.TemporaryDirectory() as carpeta,zipfile.ZipFile(src) as z, sync_playwright() as pw:
 assert not z.testzip()
 pagina=Path(carpeta)/'Montar.html'
 pagina.write_bytes(z.read('Montar.html'))
 datos['html']=hashlib.sha256(pagina.read_bytes()).hexdigest()
 b,p=abrir(pw,1152,648,game=pagina)
 p.on('pageerror',lambda e:datos['errores'].append(str(e)))
 p.wait_for_function('!!window.montura',timeout=240000)
 def avanzar(k,teclas=()):
  for key in teclas:p.keyboard.down(key)
  p.evaluate('k=>montura.avanzar(k)',k)
  for key in reversed(teclas):p.keyboard.up(key)
 def mirar(etiqueta,esperado):
  r=p.evaluate('()=>{montura.render();return montura.telemetria()}')
  datos['serie'].append([etiqueta,r])
  print(etiqueta,r['modo'],round(r['pk'],2),r.get('aviso'),flush=True)
  p.screenshot(path=out/(etiqueta+'.jpg'),quality=92,timeout=140000)
  guardar()
  assert r['modo']==esperado
  return r
 tocar=p.keyboard.press
 mirar('01_Trigo','pie')
 tocar('e');avanzar(460);mirar('02_Montar','silla')
 tocar('g');avanzar(450,['Shift','w']);mirar('03_Trote','silla')
 avanzar(2920,['Shift','w']);avanzar(90)
 alto=mirar('04_Puerta','silla')
 assert 161<alto['pk']<164 and alto['ultima']['tipo']=='altura'
 tocar('e');avanzar(120);mirar('05_Descenso','bajar')
 avanzar(190);mirar('06_Pie','pie')
 tocar('g');avanzar(955,['w']);avanzar(67)
 libre=mirar('07_Tras_el_arco','pie')
 assert libre['pk']>182
 tocar('r');avanzar(275);mirar('08_Viene','retorno')
 avanzar(640);rec=mirar('09_Recogida','pie')
 assert rec['distancia']<3.2
 tocar('e');avanzar(780)
 fin=mirar('10_Silla','silla')
 assert fin['pk']>173
 tocar('Escape')
 assert p.locator('#ayuda').is_visible()
 p.locator('#volver').click();avanzar(1)
 assert not p.locator('#ayuda').is_visible()
 datos['circuito_sin_reubicar']=True
 assert not datos['errores']
 guardar();b.close()
