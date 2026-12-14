// Construir el comparador autónomo a partir de una copia local con el movimiento de ensayo.
import {fileURLToPath}from'node:url'
import {resolve,dirname}from'node:path'
import {readFileSync as read,writeFileSync as write}from'node:fs'
import {createHash}from'node:crypto'
import assert from'node:assert/strict'
const D=dirname(fileURLToPath(import.meta.url)),S=process.env.S||resolve(D,'..')
const WEB=resolve(S,'../../PrototipoWeb'),SAL=process.env.RECTA_OUT||D
const copia=resolve(process.argv[2]||''),W=resolve(copia,'PrototipoWeb')
const sha=f=>createHash('sha256').update(read(f)).digest('hex')
const leer=f=>JSON.parse(read(f))
const {build}=await import(resolve(WEB,'node_modules/esbuild/lib/main.js'))
const eje=leer(resolve(S,'medicion_desembarco.json'))
const {extremo,longitud_eje_m,direccion_ascendente,normal_positiva}=eje
const datos={eje:{extremo,longitud_eje_m,direccion_ascendente,normal_positiva}}
const {k,extremos_t,extremos_e,alternativas}=leer(resolve(D,'Taller.json'))
datos.taller={k,extremos_t,extremos_e}
datos.m=leer(resolve(D,'Perfil_recta.json')).modulos['10']
const archivo=resolve(D,'Recta_10.glb')
assert.equal(sha(archivo),alternativas.n10.sha)
const montaje=leer(resolve(copia,'Montaje.json'))
const fuentes=Object.fromEntries(['motor.js','geo.js','control.json','locomocion.js','figuras.js','pisadas.js','borde.js'].map(k=>[k,sha(resolve(W,k))]))
assert.equal(fuentes['motor.js'],montaje.fuentes['motor.js'])
assert.equal(montaje.paso.guarda,.55)
assert(read(resolve(W,'locomocion.js'),'utf8').includes('suelo.escalera?.'))
const previos='import {escaleraAlta} from '+JSON.stringify(resolve(D,'recta.mjs'))+';\n'+
 'import {aproximar} from '+JSON.stringify(resolve(D,'pasaje.mjs'))+';\n'+
 'import n10 from '+JSON.stringify(archivo)+';\n'+
 'const {eje,m,taller}='+JSON.stringify(datos)+';\n'
const b=await build({absWorkingDir:W,
 stdin:{contents:previos+read(resolve(D,'cuerpo.js'),'utf8'),loader:'js',sourcefile:'cuerpo.js',resolveDir:W},
 bundle:true,write:false,loader:{'.glb':'base64'},legalComments:'inline',minify:true,target:'es2022'})
const html=read(resolve(D,'cuerpo.html'),'utf8')
 .replace('<!--LICENCIAS-->',()=>read(resolve(WEB,'THREE-LICENSE.txt'),'utf8').replaceAll('&','&amp;').replaceAll('<','&lt;'))
 .replace('/*CUERPO*/',()=>b.outputFiles[0].text.replaceAll('</script','<\\/script'))
const ruta=resolve(SAL,'Elvira_en_El_Salvador.html')
write(ruta,html)
const salida={fuentes,codigo:Object.fromEntries(['montar_cuerpo.mjs','cuerpo.html','cuerpo.js','recta.mjs','pasaje.mjs','enlace.mjs','paso_cmu.mjs','Recta_10.glb','Perfil_recta.json','Taller.json'].map(k=>[k,sha(resolve(D,k))])),montaje,html:sha(ruta),bytes:Buffer.byteLength(html)}
write(resolve(SAL,'Comparador.json'),JSON.stringify(salida,null,1)+'\n')
console.log('Comparador local',ruta,salida.bytes,salida.html)
