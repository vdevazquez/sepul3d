import {spawnSync} from 'node:child_process'
import {web,sitio,planeamiento} from '../Tabicas/variante.mjs'
import {resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {gzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
const fuentes=[resolve(sitio,'Visible.json'),resolve(planeamiento,'Perfil_2.json'),...['control.json','motor.js','geo.js','borde.js','contornos.json','tramado.js','firme.js'].map(f=>resolve(web,f))]
const hashes=()=>Object.fromEntries(fuentes.map(s=>[s.split('/').at(-1),createHash('sha256').update(readFileSync(s)).digest('hex')]))
const integrado=readFileSync(resolve(web,'borde.js'),'utf8').includes('export const usarTabicas=')
const informe=resolve(fileURLToPath(new URL('.',import.meta.url)),'Marcha.json')
assert(integrado)
const antes=hashes(),datos={},todos={}
for(const [id,nombre,params]of [['primera','marcha_perfil.mjs',['--primera']],['tercera','marcha_perfil.mjs',[]],['velocidad','marcha_foco.mjs',[]]]){
 let previo=null,nuevo=null
 for(const capa of ['intacto','visible']){
   const ref=integrado?(capa==='intacto'?['--import',resolve(sitio,'continuo.mjs')]:[]):(capa==='visible'?['--import',resolve(sitio,'enlazar.mjs')]:[])
   const args=[...ref,resolve(planeamiento,nombre),'nativo',...params]
   const q=spawnSync(process.execPath,args,{env:{...process.env,CAPA:capa},encoding:'utf8',maxBuffer:24*1024*1024})
   assert.equal(q.status,0,q.stderr)
   const v=JSON.parse(q.stdout)
   console.log(id,capa,v.datos.total)
   if(capa==='intacto')previo=v;else nuevo=v
 }
 assert.deepEqual(previo.filas,nuevo.filas)
 datos[id]={control:previo.datos,ensayo:nuevo.datos,iguales:previo.filas.length}
 todos[id]=nuevo.filas
}
const detalle=gzipSync(JSON.stringify(todos),{level:9})
writeFileSync(resolve(sitio,informe+'.gz'),detalle)
assert.deepEqual(antes,hashes())
const salida={version:process.version,huellas:antes,pruebas:datos,sha256_detalle:createHash('sha256').update(detalle).digest('hex'),
metodo:integrado?'Se ejecutan marcha_perfil y marcha_foco en nativo, con y sin perfilContinuo=1. La comparación entre cada fila de marcha exige igualdad exacta. Los procesos no modifican ficheros del motor.':'Se ejecutan marcha_perfil.mjs en primera y tercera persona y marcha_foco.mjs. Un segundo proceso modifica exclusivamente las caras utilizadas por los módulos de presentación, tras calcular el índice de altura. Comparación exacta de cada registro de marcha con el original de la sesión. Sin cambios en archivos del juego.'}
writeFileSync(resolve(sitio,informe),JSON.stringify(salida,null,1)+'\n')
