"""Reproduce con teclado y ratón una monta en el Trigo y el paso del Azogue."""
from pathlib import Path
import os,json,sys,hashlib,time
from resena import abrir_prueba,sync_playwright,base,archivo
directorio=base/'Vistas'
destino=base/'Capturas.json'
def firma(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
def guardar(registro):
 destino.write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n')
def comprobar():
 directorio.mkdir(exist_ok=True)
 registro={'html':firma(archivo),'toma':[1280,720],'capturas':[],'entradas':[],'errores':[]}
 with sync_playwright() as pw:
  b,p=abrir_prueba(pw)
  p.on('pageerror',lambda error:registro['errores'].append(str(error)))
  def teclear(k):
   registro['entradas'].append(['tecla',k])
   p.keyboard.press(k)
  def mover(k):
   registro['entradas'].append(['pasos',k])
   p.evaluate('n=>montura.avanzar(n)',k)
  def andar(k,tecla='w'):
   registro['entradas'].append(['mantener',tecla,k])
   p.keyboard.down(tecla)
   p.evaluate('n=>montura.avanzar(n)',k)
   p.keyboard.up(tecla)
  def vista(x,y):
   registro['entradas'].append(['orbitar',x,y])
   p.mouse.move(640,350)
   p.mouse.down()
   p.mouse.move(640+x,350+y,steps=6)
   p.mouse.up()
  def zoom(y):
   registro['entradas'].append(['rueda',y])
   p.mouse.wheel(0,y)
   p.wait_for_timeout(120)
  def foto(nombre,inicial=False):
   if not inicial:p.evaluate('montura.render()')
   datos=p.evaluate('''() => {
    const m=window.montura,{simulacion:e}=m
    return {...m.telemetria(),contactos:e.contactos,casco_utm:e.marcha.cascos.map(c=>[437250+c.p.x,4572050-c.p.z,900+c.p.y])}
   }''')
   ruta=directorio/(nombre+'.jpg')
   p.screenshot(path=ruta,quality=95,timeout=140000)
   registro['capturas'].append({'nombre':ruta.name,'sha256':firma(ruta),'estado':datos})
   registro['entradas'].append(['foto',nombre])
   guardar(registro)
   print(nombre,datos['modo'],round(datos['t'],2),round(datos['pk'],2),flush=True)
  foto('01_Trigo_costado',True)
  teclear('e')
  mover(166)
  vista(-91,37)
  zoom(-330)
  mover(111)
  foto('02_Rienda_y_estribo')
  mover(52)
  foto('03_Paso_sobre_la_silla')
  zoom(330)
  vista(84,-42)
  mover(114)
  foto('04_Castana_en_alto')
  teclear('4')
  teclear('e')
  mover(427)
  teclear('g')
  andar(419)
  vista(75,24)
  mover(60)
  foto('05_Azogue_limite')
  teclear('e')
  mover(124)
  foto('06_Descenso_en_pendiente')
  mover(148)
  foto('07_En_tierra')
  teclear('g')
  andar(924)
  mover(67)
  teclear('r')
  mover(311)
  foto('08_Llamada')
  mover(425)
  foto('09_Recuperacion')
  mover(185)
  teclear('e')
  mover(740)
  foto('10_Vuelta_a_la_silla')
  teclear('1')
  teclear('e')
  mover(166)
  vista(-176,16)
  zoom(-461)
  mover(137)
  foto('11_Apoyo_izquierdo')
  mover(145)
  teclear('g')
  p.keyboard.down('Shift')
  registro['entradas'].append(['pulsar','Shift'])
  andar(181)
  p.keyboard.up('Shift')
  registro['entradas'].append(['soltar','Shift'])
  foto('12_Trote_en_la_plaza')
  teclear('3')
  teclear('e')
  mover(320)
  andar(433)
  mover(57)
  foto('13_Falta_anchura')
  teclear('5')
  teclear('e')
  mover(430)
  teclear('g')
  andar(525)
  mover(57)
  foto('14_Azogue_regreso')
  teclear('e')
  mover(115)
  foto('15_Desmontar_hacia_la_plaza')
  teclear('Escape')
  instante=p.evaluate('montura.telemetria().t')
  mover(100)
  assert p.evaluate('montura.telemetria().t')==instante
  assert p.evaluate('montura.telemetria().pausa')
  teclear('Escape')
  assert not p.evaluate('montura.telemetria().pausa')
  registro['pausa']=True
  guardar(registro)
  b.close()
  assert not registro['errores'],registro['errores']
  assert registro['capturas'][9]['estado']['modo']=='silla'
  assert registro['capturas'][11]['estado']['aire']=='Trote'
  assert registro['capturas'][12]['estado']['ultima']['tipo']=='anchura'
  assert registro['capturas'][13]['estado']['ultima']['tipo']=='altura'
  assert registro['capturas'][14]['estado']['modo']=='bajar' 
if __name__=='__main__': comprobar()
