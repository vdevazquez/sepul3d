/** Se suelta Mayús + S a distancias consecutivas de la pared del Trigo.
 * Se comprueba también que leer la vista sin avanzar el reloj no meta un segundo paso. */
import {pathToFileURL,fileURLToPath} from 'node:url'
import {resolve} from 'node:path'
import {strict as assert} from 'node:assert'
import {writeFileSync,readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const base=process.argv[2]??fileURLToPath(new URL('../..',import.meta.url))
const web=n=>pathToFileURL(resolve(base,'PrototipoWeb',n))
const {World,comienzo}=await import(web('motor.js'))
const {wall}=await import(web('geo.js'))
const dt=1/60,res=[],red=x=>+x.toFixed(7)
for(const suave of [false,true])for(let n=145;n<=162;n++){
 const d=comienzo()
 d.lab=true
 const w=new World(d)
 w.configure(false,true)
 let anterior=w.camera(dt,false,suave),cambios=0,parcial=0,quieta=null,ultimo=null,max=0,maxVisibilidad=0
 const tecla={y:-1,run:true}
 for(let i=1;i<=n+480;i++){
  w.step(dt,i<=n?tecla:{})
  const v=w.camera(dt,false,suave)
  if(i<3||i%8===0){
    const otra=w.camera(0,false,suave)
    for(const k of ['z','arm','pitch','yaw','presencia'])assert(Math.abs(otra[k]-v[k])<.00001,k+' '+n+' '+i)
  }
  assert(!wall(v.position,.18,true,v.z),'Lente en pared')
  const paso=Math.hypot(v.position[0]-anterior.position[0],v.position[1]-anterior.position[1],v.z-anterior.z)
  max=Math.max(max,paso)
  if(i>n&&quieta===null&&w.speed<1e-5)quieta=i
  if(v.presencia>1e-7&&v.presencia<1-1e-7){
    ultimo=i
    if(quieta!==null&&i-quieta>=30)parcial++
  }
  if(v.shoulder!==anterior.shoulder)cambios++
  maxVisibilidad=Math.max(maxVisibilidad,Math.abs(v.presencia-anterior.presencia))
  anterior=v
 }
 res.push({suave,soltar:n,quieta,ultimo,parcial,cambios,brazo:red(anterior.arm),
  presencia:red(anterior.presencia),paso:red(max),saltoDeVisibilidad:red(maxVisibilidad)})
}
const resumen={prueba:'Mayús + S y 480 pasos de reposo a 60 Hz. Parcial desde medio segundo después de pararse.',
 huellas:Object.fromEntries(['motor.js','distancia.js','viraje.js'].map(n=>[n,createHash('sha256').update(readFileSync(web(n))).digest('hex')])),
 casos:res.length,estables:res.filter(r=>!r.parcial).length,maxPaso:Math.max(...res.map(r=>r.paso)),
 maximaVariacion:Math.max(...res.map(r=>r.saltoDeVisibilidad))}
console.log(resumen)
if(process.argv[3])writeFileSync(process.argv[3],JSON.stringify({...resumen,medidas:res},null,1)+'\n')
assert.equal(resumen.estables,resumen.casos)
assert(res.every(r=>r.cambios<3&&r.paso<.14))
