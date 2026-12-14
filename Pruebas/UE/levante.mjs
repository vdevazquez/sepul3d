// Ejecuta en origen las dos baterías que reconstruyen partidas sintéticas.
// Se publica la tabla numérica en centímetros NE y radianes. El ejecutable
// de prueba de C++ no requiere Node, el visor, ni una partida del usuario.
import { strict as assert } from 'node:assert'
import { readFileSync,writeFileSync,mkdtempSync,unlinkSync,rmdirSync } from 'node:fs'
import { join } from 'node:path'
import { tmpdir } from 'node:os'
import { fileURLToPath } from 'node:url'
import { execFileSync } from 'node:child_process'
import { PLANO, adaptarPlano } from '../../PrototipoWeb/continuidad.js'

const base=new URL('../../Arte/Subida/Frentes/Bordes/Pavimento/AccesoEste/',import.meta.url)
const carpeta=mkdtempSync(join(tmpdir(),'sepulveda-levante-'))
const registros=[],grupos=Array(10).fill(0)
assert.equal(PLANO,10)
try{
 for(const prueba of ['reanudacion','mixtas']){
  const funciones=fileURLToPath(new URL(prueba+'.mjs',base))
  const salida=join(carpeta,prueba+'.txt')
  try{
   execFileSync(process.execPath,[funciones,'--ue',salida],{stdio:['ignore','pipe','inherit']})
   const [num,...filas]=readFileSync(salida,'utf8').trimEnd().split('\n')
   assert.equal(filas.length,Number(num))
   for(const linea of filas){
    const datos=linea.split(/\s+/).map(Number)
    assert(datos.length===12&&datos.every(Number.isFinite))
    assert([0,1].includes(datos[0])&&datos[1]>=0&&datos[1]<8)
    registros.push(linea)
    grupos[datos[1]]++
    if(datos[0]!==1)continue
    const n=datos[4]-datos[6],e=datos[5]-datos[7],l=Math.hypot(n,e)
    for(const [limite,k] of [[184,8],[310,9]]){
     if(Math.abs(l-limite)>1e-8)continue
     // Sesgo simétrico de 0,5 y de 2 nanómetros para ensayar ambos
     // lados del umbral y de la tolerancia editorial de 1 nanómetro.
     for (const delta of [-2,-.5,.5,2]){
      const t=(limite+delta*1e-7)/l
      const p=[(datos[7]+t*e)/100,(datos[6]+t*n)/100],m=[datos[7]/100,datos[6]/100]
      const d={p:p.slice(),m:m.slice(),lab:true,plano:7,s:{ramal:true},ma:datos[2],trail:[]}
      assert(adaptarPlano(d))
      const puntos=[p,m,d.p,d.m].flatMap(([x,y])=>[100*y,100*x])
      registros.push([1,k,datos[2],d.ma,...puntos].join(' '))
      grupos[k]++
     }
    }
   }
  }finally{
   try{unlinkSync(salida)}catch(error){if(error.code!=='ENOENT')throw error}
  }
 }
}finally{rmdirSync(carpeta)}
assert(grupos.every(n=>n>=20))
const fichero=new URL('levante.txt',import.meta.url)
const texto=[registros.length,...registros].join('\n')+'\n'
if(process.argv.includes('--comprobar'))assert.equal(readFileSync(fichero,'utf8'),texto)
else writeFileSync(fichero,texto)
console.log('117 OK  Guardados de Levante · '+registros.length+' casos sintéticos distribuidos en '+grupos.join(', ')+'.')
