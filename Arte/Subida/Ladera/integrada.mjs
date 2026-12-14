// Las trazas completas se contrastan con los dos registros de validación.
import {strict as assert} from 'node:assert'
import {readFileSync as read, writeFileSync as write} from 'node:fs'
import {createHash} from 'node:crypto'
import {resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
const R=fileURLToPath(new URL('.',import.meta.url)),f=k=>resolve(process.env.LADERA_TMP,'Integrada',k)
const ref=JSON.parse(read(resolve(R,'Validacion.json'))).protegida
const out={version:process.version,trazas:[],pasos:0}
for(const suf of ['','_adicional']){
 const file=f('Camaras_protegida'+suf+'.json'),q=JSON.parse(read(file))
 const sha=createHash('sha256').update(read(file+'.gz')).digest('hex')
 const clave=suf?'giro_marcha':'giro'
 assert.equal(sha,ref.coste[clave].sha_traza)
 assert.deepEqual(q.giro,ref.pruebas[clave])
 if(!suf){assert.deepEqual(q.marcha,ref.pruebas.marcha);out.sumas=q.sumas}
 else assert.deepEqual(q.sumas,out.sumas)
 assert.deepEqual(q.cruces,ref.cruces)
 const pasos=q.pruebas.map(p=>p.pasos).reduce((a,b)=>a+b)
 out.trazas.push({clave,sha,pasos,pruebas:q.pruebas.length,tiempos:q.rendimiento})
 out.pasos+=pasos
}
console.log(out.pasos,out.trazas.map(q=>q.sha))
if(process.argv.includes('--guardar'))write(resolve(process.env.SALIDA||R,'Integrada.json'),JSON.stringify(out,null,1)+'\n')
