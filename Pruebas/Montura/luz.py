"""Regenera vistas de control Three.js en un archivo local."""
from pathlib import Path
import sys, os, json,subprocess,base64
from playwright.sync_api import sync_playwright
carpeta=Path(__file__).resolve().parent
sys.path.insert(0,str(carpeta.parent))
from browser import abrir
def preparar():
 temporal=carpeta/'tmp'
 temporal.mkdir(exist_ok=True)
 salida=temporal/'lectura.html'
 script="""
 const {buildSync}=require('../../PrototipoWeb/node_modules/esbuild')
 const result=buildSync({entryPoints:['luz.mjs'],bundle:true,write:false,format:'iife',target:'es2022',minify:true})
 require('node:fs').writeFileSync('tmp/lectura.html','<!doctype html><meta charset="utf-8"><style>body{margin:0}</style><body><script>'+result.outputFiles[0].text.replaceAll('</script','<\\/script')+'</script>')
 """
 subprocess.run(['node','-e',script],cwd=carpeta,check=True)
 return salida
if __name__=='__main__':
 archivo=preparar()
 with sync_playwright() as pw:
  b,p=abrir(pw,900,620,game=archivo)
  print(p.evaluate('window.muestra.dibujar()'),flush=True)
  vistas=[[[3.28,1.27,-3.22],[0,1,-.13]],[[-4.34,1.12,-.14],[0,1,-.14]],[[-1.28,1.63,-1.98],[0,1.567,-1.033]],[[-2.8,1.42,3.54],[0,1,-.04]]]
  if len(sys.argv)>1:
   angulos={'lado':[-6.06,1.425,-.15],'ojos':[-3.43,1.53,-4.81],'nuca':[-5.27,1.82,3.37],'grupa':[.0,1.31,5.48],'derecha':[5.41,1.44,.05],'frente':[0,1.52,-5.52],'tres':[3.74,1.61,-4.27],'arriba':[-2.65,4.7,1.94]}
   vistas=[[angulos.get(k.split(':')[0],angulos['lado']),[0,1.203,-.14],sys.argv[1],int(k.split(':')[-1])] for k in sys.argv[2:]]
  for i,v in enumerate(vistas):
   p.evaluate('v=>window.muestra.dibujar(...v)',v)
   foto=p.evaluate("document.querySelector('canvas').toDataURL('image/jpeg',.942).split(',')[1]")
   (carpeta/'tmp'/f'taller{i}.jpg').write_bytes(base64.b64decode(foto))
  b.close()
