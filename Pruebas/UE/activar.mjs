// Cambio de referencia a ensayo en el pórtico. Los puntos de esta rejilla
// incluyen invasiones deliberadas en una capa. No son puntos de aparición.
import { readFileSync,writeFileSync } from 'node:fs'
import { strict as assert } from 'node:assert'
import { invadido } from '../../PrototipoWeb/geo.js'
import { estorbaLevante } from '../../PrototipoWeb/recuperarLevante.js'
import C from '../../PrototipoWeb/control.json' with {type:'json'}
const registros=[]
for(let i=0;i<=40;++i)for(let j=0;j<=40;++j){
 const q=[-79+.25*i,38+.25*j],fijo=[8.72,-44.08]
 const angulo=((j*5+i*13)%16)*Math.PI/8
 const a=[q[0]+2.3*Math.sin(angulo),q[1]+2.3*Math.cos(angulo)]
 for(const [p,m,ramal] of [[q,fijo,false],[fijo,q,false],[q,a,true]]){
  const d={p,m,ma:angulo,s:{ramal}}
  const bloqueo=estorbaLevante(d)
  const persona=invadido(p,C.radioElvira)
  const mula=invadido(m,C.radioMula)
  const xy=[p,m].flatMap(([x,y])=>[100*y,100*x])
  registros.push([+ramal,angulo,...xy,+bloqueo,+persona,+mula].join(' '))
 }
}
const nombre=new URL('activar.txt',import.meta.url)
const salida=[registros.length,...registros].join('\n')+'\n'
if(process.argv.includes('--comprobar'))assert.equal(readFileSync(nombre,'utf8'),salida)
else writeFileSync(nombre,salida)
console.log('122 OK  Conmutación · '+registros.length+' escenas de prueba junto al pórtico con ambas posiciones, la cuerda y el volumen de la mula.')
