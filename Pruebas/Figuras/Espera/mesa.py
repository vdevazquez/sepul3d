from pathlib import Path
from playwright.sync_api import sync_playwright
import json,base64,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
from browser import abrir
perfil=sys.argv[1]if len(sys.argv)>1 else 'Actual'
salida=D/('Mesa'+perfil);salida.mkdir(exist_ok=True)
with sync_playwright()as pw:
 b,p=abrir(pw,1640,620,game=D/'Mesa.html')
 p.set_default_timeout(25000)
 p.wait_for_function("()=>!!window.mesa")
 for k,arg in [('original',dict(renovar=0)),('frente',{}),('puesto',dict(d=.58,orientar=1)),('perfil',dict(d=-1.22)),('espalda',dict(d=2.96))]:
  q=p.evaluate('o=>mesa(o)',arg)
  (salida/(k+'.jpg')).write_bytes(base64.b64decode(q.pop('foto')))
  print(k,q,flush=True)
 b.close()
