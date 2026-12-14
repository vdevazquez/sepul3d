"""Lectura a 1280 × 720 con la página empaquetada. No se abre ninguna URL externa."""
from pathlib import Path
import sys, os, json
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from browser import abrir
archivo=base.parent.parent/'Arte/Montura/Montar.html'
def abrir_prueba(pw,w=1280,h=720):
 b,p=abrir(pw,w,h,game=archivo)
 p.set_default_timeout(100000)
 p.wait_for_function('window.montura!==undefined && document.getElementById("carga").hidden',timeout=200000)
 return b,p
if __name__=='__main__':
 destino=base/'tmp'
 destino.mkdir(exist_ok=True)
 with sync_playwright() as pw:
  b,p=abrir_prueba(pw)
  def foto(nombre):
   print(nombre,p.evaluate('montura.telemetria()'),flush=True)
   p.screenshot(path=destino/(nombre+'.jpg'),quality=94)
  def sim(n,mostrar=True):
   p.evaluate('([n,mostrar])=>{montura.avanzar(n);if(mostrar)montura.render()}',[n,mostrar])
  foto('calle0')
  p.keyboard.press('e')
  sim(316)
  foto('calle1')
  sim(115)
  foto('calle2')
  p.keyboard.press('g')
  p.keyboard.down('w')
  p.keyboard.down('Shift')
  sim(184)
  foto('calle3')
  b.close()
