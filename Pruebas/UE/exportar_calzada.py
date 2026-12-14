"""Reúne las tres teselas de Canvas compartidas por Three.js, Blender y UE.

Python 3.10+, Playwright y Chromium solo durante la exportación. La lectura
de PNG y la comprobación de fuentes funcionan sin navegador ni conexión.
"""
import argparse
import base64
import json
from pathlib import Path
import shutil
import sys
sys.dont_write_bytecode=True
from png8 import codificar,leer,sha

proyecto=Path(__file__).resolve().parents[2]
archivo=proyecto/'PrototipoWeb'/'firme.js'
aqui=proyecto/'Arte'/'Luz'/'Calzadas'
familias={
    'Losa':('losa_clara',3.25,.004),
    'Azogue':('adoquin_azogue',1.86,.012),
    'Plaza':('adoquin_plaza',1.86,.012),
}
def generador():
    texto=archivo.read_text(encoding='utf-8')
    i=texto.index('function paño(tipo)')
    fin=texto.index('\n}',i)+2
    cuerpo=texto[i:fin]
    assert cuerpo.count('new T.')==1 and 'new T.CanvasTexture(canvas)' in cuerpo
    assert 'material.bumpMap=map' in texto and "tipo==='losa_clara'?.004" in texto
    return cuerpo

def lineal(x):
    u=x/255.
    return round(255*(u/12.92 if u<=.04045 else ((u+.055)/1.055)**2.4))

def crear(tipo,cuerpo,pagina):
    # Se extrae el lienzo antes de crear la textura de Three. No se cambian
    # el orden de las llamadas a azar, las dimensiones ni las reglas de mezcla.
    recorte=cuerpo[:cuerpo.index('const map=new T.CanvasTexture(canvas)')]
    expresion="""tipo=>{
      %s
      const rgba=c.getImageData(0,0,n,n).data
      let cadena=''
      for(let i=0;i<rgba.length;i+=16384)cadena+=String.fromCharCode(...rgba.subarray(i,i+16384))
      return {w:n,h:n,flujo:btoa(cadena)}
      }
      return paño(tipo)
    }"""%recorte
    valores=pagina.evaluate(expresion,tipo)
    assert valores['w']==valores['h']==512
    rgba=base64.b64decode(valores['flujo'],validate=True)
    assert len(rgba)==4*512*512 and set(rgba[3::4])=={255}
    rgb=bytearray(3*512*512)
    for k in range(3):rgb[k::3]=rgba[k::4]
    return rgb

def volcar(nombre,cuadro,navegador=None,version=''):
    tipo,periodo,escala=familias[nombre]
    color=nombre+'.png'
    relieve='Altura'+('' if nombre=='Losa' else '_'+nombre)+'.png'
    tabla=bytes(map(lineal,range(256)))
    if navegador:
        rgb=crear(tipo,cuadro,navegador)
        altura=rgb[::3].translate(tabla)
        (aqui/color).write_bytes(codificar(rgb,512,3,'sRGB'))
        (aqui/relieve).write_bytes(codificar(altura,512,1,'lineal'))
    bloque=(aqui/color).read_bytes()
    alto=(aqui/relieve).read_bytes()
    rgb=leer(bloque,512,3,'sRGB')
    altura=leer(alto,512,1,'lineal')
    assert rgb[::3].translate(tabla)==altura
    meta=aqui/(nombre+'.json')
    if not navegador: version=json.loads(meta.read_text(encoding='utf-8'))['chromium']
    datos=dict(tipo=tipo,w=512,h=512,periodo=periodo,imagen_color=color,imagen_altura=relieve,
               color=sha(bloque),altura=sha(alto),altura_m=escala,chromium=version,
               origen='PrototipoWeb/firme.js · paño(tipo)',sha256_funcion=sha(cuadro.encode()),
               imagen='PNG sin inversión, desde la fila superior de Canvas. RGB sRGB y gris lineal de su canal rojo descodificado.',
               uv='En Blender y Three se conserva la UV. En Unreal usar (U,1−V). Repetición periódica en ambos sentidos.',
               alcance='Textura de ensayo. Relieve de sombreado sin desplazamiento de rasante ni colisión.')
    if navegador: meta.write_text(json.dumps(datos,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    else:assert json.loads(meta.read_text(encoding='utf-8'))==datos
    print(nombre,datos['color'][:12],datos['altura'][:12],periodo,'m ·',round(escala*1000),'mm')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--comprobar',action='store_true')
    p.add_argument('--chromium',default=shutil.which('chromium'))
    opciones=p.parse_args()
    cuadro=generador()
    if opciones.comprobar:
        for nombre in familias:volcar(nombre,cuadro)
        return
    from playwright.sync_api import sync_playwright
    aqui.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=opciones.chromium or None,
            args=['--disable-dev-shm-usage','--disable-gpu','--force-color-profile=srgb'])
        pagina=browser.new_page()
        pagina.route('**/*',lambda peticion:peticion.abort())
        for nombre in familias:volcar(nombre,cuadro,pagina,browser.version)
        browser.close()

if __name__=='__main__':main()
