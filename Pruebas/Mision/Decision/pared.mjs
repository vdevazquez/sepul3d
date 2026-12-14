// Localizar el contacto de las maniobras de roces.js contra la geometría
// utilizada por la partida. La posición del banco se redondeó a 0,01 mm.
import {readFileSync as leer,writeFileSync as escribir} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const [proyecto,ruta,salida]=process.argv.slice(2)
if(!salida)throw Error('Indica la raíz del proyecto, el banco de roces y el informe de salida.')
const url=k=>pathToFileURL(resolve(proyecto,'PrototipoWeb',k))
const {wall,usarNube}=await import(url('geo.js'))
const archivo=k=>resolve(ruta,k+'.json')
const sha=f=>createHash('sha256').update(leer(f)).digest('hex')
const {fuentes,resultados}=JSON.parse(leer(archivo('Indice')))
for(const clave of ['geo.js','control.json'])assert.equal(sha(url(clave)),fuentes[clave])
assert.equal(sha(new URL('roces.js',import.meta.url)),fuentes.roces)
const {radioElvira:r}=JSON.parse(leer(url('control.json')))
const informe={fuentes,registro:sha(archivo('Indice')),radio_m:r,contacto_mm:1,variantes:{}}
for(const nombre of Object.keys(resultados).filter(k=>k.startsWith('roce'))){
 const datos=JSON.parse(leer(archivo(nombre)))
 assert.deepEqual(datos.fuentes,fuentes)
 assert.deepEqual(datos.s,resultados[nombre])
 const serie=datos.serie
 assert.equal(serie.length,500)
 const paredes={},perforaciones=[]
 let primero=null,ultimo=null
 for(const q of serie.slice(349)){
  const cerca=wall(q.p,r+.001,usarNube)
  if(!cerca)continue
  paredes[cerca.id]=(paredes[cerca.id]||0)+1
  if(primero===null)primero=q.i
  ultimo=q.i
  if(cerca.d<r-.00051)perforaciones.push(q.i)
 }
 informe.variantes[nombre]={primero,ultimo,pasos_por_pared:paredes,perforaciones}
 if(nombre==='roceD0'){
  informe.eje= [348,349,360,444,499].map(i=>{
    const q=serie[i],c=wall(q.p,r+.001,usarNube)
    return {i,p:q.p,rumbo:q.yaw,orientacion:q.a,v:q.v,contacto:c&&{id:c.id,d_m:+c.d.toFixed(5),p:c.c.map(x=>+x.toFixed(5))}}
  })
 }
}
assert.equal(Object.keys(informe.variantes).length,17)
escribir(salida,JSON.stringify(informe,null,1)+'\n')
