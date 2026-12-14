// Lee el motor en disco, sin interceptar módulos ni insertar geometría.
// node verificar_nativo.mjs [--guardar]
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {spawnSync} from 'node:child_process'
import {gunzipSync,gzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
const url=f=>new URL(f,import.meta.url),file=f=>readFileSync(url(f)),hash=f=>createHash('sha256').update(file(f)).digest('hex')
const WEB='../../../PrototipoWeb/',borde=WEB+'borde.js',geo=WEB+'geo.js',motor=WEB+'motor.js'
const fuentes=['./Perfil_2.json','../Desembarco.json','../PiePretil.json','../medicion_desembarco.json',
  '../../Nube/suelo2025.json',borde,geo,motor,WEB+'contornos.json',WEB+'control.json',
  './marcha_perfil.mjs','./marcha_foco.mjs','./Marchas.json.gz','./Primera.json.gz','./Detalle_carrera.json.gz']
const sha=Object.fromEntries(fuentes.map(f=>[f,hash(f)]))
assert.equal(sha['./Perfil_2.json'],'567e74d713e916ee645775e0206f2b08818eaf2b73ae28ecc2cf3a914f381d1a')
assert(file(borde).toString().includes('Perfil_2.json'),'El ensayo todavía no está activado en el motor.')
const resultados={},filas={}
for(const [nombre,script,opciones,anterior,variante]of [
  ['tercera','marcha_perfil.mjs',[],'Marchas.json.gz','dos'],
  ['primera','marcha_perfil.mjs',['--primera'],'Primera.json.gz','dos'],
  ['carrera','marcha_foco.mjs',[],'Detalle_carrera.json.gz','moderado']
]){
  const run=spawnSync(process.execPath,[fileURLToPath(url(script)),'nativo',...opciones],{encoding:'utf8',maxBuffer:24*1024*1024})
  assert.equal(run.status,0,run.stderr)
  const d=JSON.parse(run.stdout),actual=d.filas,previo=JSON.parse(gunzipSync(file(anterior)))[variante]
  assert.equal(previo.length,actual.length)
  const cambios=[]
  for(let i=0;i<actual.length;i++){
    const a=actual[i],b=previo[i]
    if(JSON.stringify(a)!==JSON.stringify(b)){
      cambios.push(i)
    }
  }
  const problemas=actual.filter(t=>!t.completa)
  resultados[nombre]={...d.datos,
    respecto_ensayo:{referencia:anterior,variante,coinciden:actual.length-cambios.length,diferencias:cambios},
    detenidas:problemas.map(t=>({tipo:t.clase,sentido:t.sentido,suave:t.suave,posicion:t.final}))}
  filas[nombre]=actual
  console.log(nombre,JSON.stringify(d.datos.total),'distintos',cambios.length)
  assert(problemas.every(t=>t.clase==='lateral'&&t.sentido===1))
  assert.equal(problemas.length,nombre==='carrera'?0:2)
  assert.equal(d.datos.total.contactos,0)
  assert.equal(d.datos.total.camara_baja,0)
  assert.equal(d.datos.total.inversiones,0)
}
for(const f of fuentes)assert.equal(hash(f),sha[f],f+' cambió mientras se ensayaba')
if(process.argv.includes('--guardar')){
  writeFileSync(url('./Detalle_nativo.json.gz'),gzipSync(JSON.stringify(filas),{level:9}))
  writeFileSync(url('./Prueba_nativa.json'),JSON.stringify({
    node:process.version,fecha:new Date().toISOString().slice(0,10),sha256:sha,
    metodo:'Motor nativo y perfil incorporado. No se altera ningún módulo, catálogo, dato de colisión, inclinación ni velocidad en memoria. Cada marcha usa una partida de prueba nueva a 60 Hz. La prueba de carrera reproduce entradas desde fuera de la franja. Se conserva la doble parada histórica de la lateral al bajar en cada perspectiva.',
    referencia:'Las series de primera y tercera persona comparan con la propuesta anterior al ajuste de velocidad. La serie de carrera se compara con el ensayo del ajuste moderado.',
    archivo:'Detalle_nativo.json.gz',sha256_detalle:hash('./Detalle_nativo.json.gz'),resultados},null,1)+'\n')
}
