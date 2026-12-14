// El motor web define las cápsulas en ENU, los ensayos C++ las leen en NEU.
// Los giros de control amplían los propios de un fotograma para intentar romper el contacto.
import { strict as assert } from 'node:assert'
import { readFileSync,writeFileSync } from 'node:fs'
import { cuello,despeje as hueco,admitir } from '../../PrototipoWeb/contactoMula.js'
import { pasoLab,hill,access } from '../../PrototipoWeb/geo.js'
import { calle } from '../../PrototipoWeb/llegada.js'

const filas=[]
const punto=(p,a,s,o=0)=>[p[0]+Math.sin(a)*s+Math.cos(a)*o,p[1]+Math.cos(a)*s-Math.sin(a)*o]
const rutas=[calle,access,hill,pasoLab]
for(const ruta of rutas){
 for(let i=0;i<16;i++){
  const pk=(i+.43)/16*ruta.length
  const m=ruta.at(pk),meta=ruta.at(pk+.25)
  for(let j=0;j<16;j++){
   const inicio=Math.atan2(meta[0]-m[0],meta[1]-m[1])+Math.PI*(j+.17)/8
   const antes=cuello(m,inicio),lado=(i+j)%2===1?-1:1
   const p=punto(antes[3].extremo,inicio,-.10+.17*Math.cos(i*8+j),lado*(j%5===0?.39:.666))
   const objetivo=inicio+lado*(j%3===2?-.14:.135)
   const propuesta=punto(m,objetivo,.028*Math.sin((i+1)*(j+1)))
   const d={m,p,ma:objetivo}
   const admitido=admitir(d,inicio,propuesta,antes)
   const final=hueco(p,cuello(admitido,d.ma))
   assert(final>=Math.min(hueco(p,antes),.0001)-1.e-9)
   const fila=[m,inicio,p,propuesta,objetivo,antes[0],antes[3].extremo,hueco(p,antes),admitido,d.ma,final]
   filas.push(fila.flat().map(q=>+q.toFixed(11)).join(' '))
  }
 }
}
const archivo=new URL('./testera.txt',import.meta.url)
const tabla=filas.length+'\n'+filas.join('\n')+'\n'
if(process.argv.includes('--comprobar'))assert.equal(readFileSync(archivo,'utf8'),tabla)
else writeFileSync(archivo,tabla)
console.log('104 OK  Cuello y cabezada ·',filas.length,'aproximaciones al prototipo, incluidas pendientes de El Salvador.')
