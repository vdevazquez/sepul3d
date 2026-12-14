"""Construir una variante independiente del motor sin escribir en la partida, el catálogo ni los modelos."""
from pathlib import Path
import shutil,json,sys,argparse,os
from congelar import sha,raiz,D
def leer(f):return json.loads(Path(f).read_text())
def activar(origen,destino,camara=True,opciones=None):
  if origen==raiz or destino==raiz or raiz in destino.parents or origen in destino.parents:
    raise ValueError('Usar dos carpetas de ensayo fuera del proyecto.')
  if not (origen/'Suma_ensayo.json').is_file():raise ValueError('Primero preparar una copia con congelar.py.')
  if destino.exists():raise FileExistsError(destino)
  shutil.copytree(origen,destino,symlinks=True)
  web=destino/'PrototipoWeb';s=destino/'Arte/Subida';sal=s/'Recta'
  sal.mkdir(exist_ok=True)
  motor=web/'motor.js'
  assert not motor.is_symlink() and destino in motor.resolve().parents
  texto=motor.read_text();codigo=sha(motor)
  marcador='if(!stairs&&!f&&!s.ramal&&input.run)targetSpeed=pasoLateral(d.p,dir,targetSpeed)'
  assert texto.count(marcador)==1
  texto=texto.replace(marcador,marcador+'\n  if(usarNube&&d.lab&&!s.ramal)targetSpeed=ritmoAlto.limitar(d.p,dir,targetSpeed,!!input.run&&!f)')
  eje=leer(s/'medicion_desembarco.json')
  p=leer(D/'Perfil_recta.json')['ajuste_2025']['cambios']
  t=leer(D/'Taller.json')
  tramo=dict(k=t['k'],inferior=p[0][0],superior=p[1][0],izquierda=t['extremos_e'][1],derecha=t['extremos_e'][0])
  paso=opciones and opciones.get('paso')or{}
  lente=opciones and opciones.get('camara')or{}
  for f in ('ritmo.mjs','enfoque.mjs'):shutil.copyfile(D/f,sal/f)
  previo="import {ritmoDeLlegada} from '../Arte/Subida/Recta/ritmo.mjs'\n"
  preparo="const ritmoAlto=ritmoDeLlegada(ejeFinal,"+json.dumps(tramo)+","+json.dumps(paso)+")\n"
  if camara:
    previo+="""import {reservar as previsionEscalera} from '../Arte/Subida/Recta/enfoque.mjs'
import sombraAlta from '../Arte/Subida/Ladera/Techo.json' with {type:'json'}
import pretilAlto from '../Arte/Subida/mobiliario_pretil.json' with {type:'json'}
"""
    preparo+="const miraAlta=previsionEscalera(sombraAlta,ejeFinal,"+json.dumps(lente)+",pretilAlto)\n"
    clave='if(ladera)fraction=resguardo.retirar(d.p,eye,target,endY,fraction,ramaje,pitch)'
    assert texto.count(clave)==1
    texto=texto.replace(clave,clave+'\n  if(ladera)fraction=miraAlta.anticipar(d.p,eye,target,endY,fraction,ramaje,height,dt,this.rectaLocal??={},resguardo,pitch,this.arm,length)')
  assert texto.count('export {C}')==1
  motor.write_text(previo+texto.replace('export {C}',preparo+'export {C}'))
  fuentes={k:sha(web/k)for k in ['motor.js','geo.js','borde.js','control.json','continuidad.js','contornos.json']}
  for k in ('geo.js','borde.js','control.json','continuidad.js','contornos.json'):
    assert fuentes[k]==sha(origen/'PrototipoWeb'/k)
  info=dict(motor_anterior=codigo,fuentes=fuentes,ensayo='Solo ajuste de velocidad objetivo y, opcionalmente, de cámara. Sin cambiar geometría, contornos, alturas, marcadores de escalera ni guardados.',tramo=tramo,paso=paso,camara=lente if camara else None,
      calculos={k:sha(D/k)for k in ['Perfil_recta.json','Taller.json','ritmo.mjs','enfoque.mjs']})
  (destino/'Montaje.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
  print('Motor de prueba',fuentes['motor.js'][:12],destino)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('origen',type=Path);p.add_argument('destino',type=Path)
 p.add_argument('--solo-paso',action='store_true');p.add_argument('--opciones',default='{}')
 a=p.parse_args()
 activar(a.origen.resolve(),a.destino.resolve(),not a.solo_paso,json.loads(a.opciones))

