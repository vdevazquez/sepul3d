"""Aislar el margen de lente en una copia externa, conservando el resto del motor."""
from pathlib import Path
import argparse,shutil,difflib,json
from congelar import raiz,D,sha
def ensayo(base,destino,retirar=False,teatro=False):
    if raiz in destino.parents or raiz==destino or destino==base or base in destino.parents:
        raise ValueError('Usar una carpeta de prueba nueva fuera del proyecto.')
    if destino.exists():raise FileExistsError(destino)
    if base==raiz or not (base/'Suma_ensayo.json').is_file():raise ValueError('Preparar primero una copia con congelar.py.')
    shutil.copytree(base,destino,symlinks=True)
    web=destino/'PrototipoWeb';motor=web/'motor.js'
    lente=destino/'Arte/Subida/Recta/lente.js'
    for f in [motor,lente]:assert not f.is_symlink() and destino in f.resolve().parents
    antes=motor.read_text();ahora=antes
    referencia="import {resguardo} from '../Arte/Subida/Ladera/camara.js'"
    alta=referencia+"\nimport {reservarLente} from '../Arte/Subida/Recta/lente.js'"
    clave='  if(ladera)fraction=resguardo.retirar(d.p,eye,target,endY,fraction,ramaje,pitch)'
    margen=clave+'\n  if(ladera)fraction=reservarLente(d.p,eye,target,endY,fraction,ramaje,height,dt,this.arm,length,sinVista)'
    inicio='  this.vistaIniciada=true'
    pares=[(referencia,alta),(inicio,'  const sinVista=!this.vistaIniciada\n'+inicio),(clave,margen)]
    paso='  const ordinaria=!this.follow&&!first&&!zona&&!ladera'
    teatro=teatro or retirar and 'const pesoTeatro=' in antes
    if teatro:
        adaptado="""  // Al terminar la guía de bajada se recupera el margen lateral del paseo.
  // Preparar el brazo antes de ceder el control junto al saliente del Teatro.
  if(!first&&this.follow?.line===hill&&this.follow.direction===-1&&this.follow.end===0){
    const pesoTeatro=alisar((2.72-hill.near(d.p).m)/2.37)
    if(pesoTeatro){
      const margen=despejar(this,eye,target,endY,fraction)
      fraction=Math.min(fraction,Math.max(this.arm-6.5*dt/length,fraction+pesoTeatro*(margen-fraction)))
    }
  }
"""+paso
        pares.append((paso,adaptado))
    for vieja,nueva in pares:
        assert antes.count(vieja)==1 and antes.count(nueva)==int(retirar)
        ahora=ahora.replace(nueva,vieja)if retirar else ahora.replace(vieja,nueva)
    if retirar:assert sha(lente)==sha(D/'lente.js')
    else:
        lente.parent.mkdir(exist_ok=True,parents=True)
        if lente.exists():assert sha(lente)==sha(D/'lente.js')
        else:shutil.copyfile(D/'lente.js',lente)
    motor.write_text(ahora)
    lineas=difflib.unified_diff(antes.splitlines(True),ahora.splitlines(True),fromfile='a/PrototipoWeb/motor.js',tofile='b/PrototipoWeb/motor.js')
    (destino/'MotorLente.diff').write_text(''.join(lineas))
    registro=destino/'Suma_ensayo.json'
    fuentes=json.loads(registro.read_text())
    for f in [motor,lente]:fuentes[str(f.relative_to(destino))]=sha(f)
    registro.write_text(json.dumps(fuentes,ensure_ascii=False,indent=1,sort_keys=True)+'\n')
    print('Retirar'if retirar else 'Añadir','margen a la copia',destino,'motor',sha(motor)[:12],'lente',sha(lente)[:12])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path);p.add_argument('destino',type=Path)
    p.add_argument('--retirar',action='store_true');p.add_argument('--teatro',action='store_true')
    a=p.parse_args()
    ensayo(a.base.resolve(),a.destino.resolve(),a.retirar,a.teatro)
