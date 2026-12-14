// Compara la misma fórmula de mezcla aplicada a los vértices en XY de la geometría de Blender.
import {readFileSync} from 'node:fs'
import {mezclaEnBorde,periodo} from '../../PrototipoWeb/mezcla.js'
const q=JSON.parse(readFileSync(0,'utf8'))
if(!['LF02','BA01','BA02'].includes(q.id)||periodo!==1.82)throw Error('Verificar la edición de los paños tonales')
const tonos=q.puntos.map(([x,y])=>{
 const f=.91+.047*Math.sin(x*1.72+Math.cos(y*.68))+.026*Math.cos(y*2.7+x)
 return [f,f,f,mezclaEnBorde(x,y,q)]
})
process.stdout.write(JSON.stringify(tonos))
