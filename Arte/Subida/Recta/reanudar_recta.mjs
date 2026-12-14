// Comparación exacta de carga, segunda carga y selección de capas sobre tres copias físicas.
import {fileURLToPath}from'node:url'
import {resolve,dirname}from'node:path'
import {writeFileSync as write}from'node:fs'
import {createHash}from'node:crypto'
import assert from'node:assert/strict'
import {sha,leerMotor,muestreo,partidas,grada}from'./partidas_altas.mjs'
const D=dirname(fileURLToPath(import.meta.url)),SAL=process.env.RECTA_OUT||D
const args=process.argv.slice(2).filter(v=>!v.startsWith('--'))
assert.equal(args.length,3,'Dar rutas de tres copias, base, paso y paso con cámara.')
const raices=args.map(p=>resolve(p)),motores=await Promise.all(raices.map(d=>leerMotor(d)))
const resumen={},huella=createHash('sha256')
let n=0
function comparar(d,nombre){
 let prev=null
 const b=resumen[nombre]??={n:0,cambio:0,ramal:0,hilo:0,impulso:0,fueraCentro:0,admiteCapas:0,trail:0,rondaAlCambiarAPlanoBase:0}
 for(const [j,{M,G}] of motores.entries()){
   const w=new M.World(structuredClone(d)),dos=new M.World(structuredClone(w.data))
   const capas=[[true,true],[false,false],[true,false],[false,true]].map(v=>w.configure(...v))
   const actual=JSON.stringify([w.data,w.ajustePlano,w.vel,capas,G.height(d.p),G.height(d.m)])
   assert.equal(dos.ajustePlano,false)
   assert.equal(JSON.stringify(dos.data),JSON.stringify(w.data))
   assert.deepEqual(w.data.s,d.s)
   if(j===0){
    prev=actual
    huella.update(actual)
    assert.equal(w.data.plano,10)
    if(d.plano===10){
     // Al copiar un guardado del ensayo al Catastro original, una ronda puede
     // quedar dentro de una parcela cerrada y el motor de referencia la retira.
     const prueba=structuredClone(d)
     if(!d.lab&&d.rondaLope&&!w.data.rondaLope){delete prueba.rondaLope;b.rondaAlCambiarAPlanoBase++}
     assert.equal(JSON.stringify(w.data),JSON.stringify(prueba))
    }
    b.n++;n++
    if(w.ajustePlano)b.cambio++
    if(d.s.ramal)b.ramal++
    if(d.hilo)b.hilo++
    if(d.impulso)b.impulso++
    if(d.trail.length)b.trail++
    if(capas.every(Boolean))b.admiteCapas++
    if((grada(d.p)&&!G.onStairs(d.p))||(grada(d.m)&&!G.onStairs(d.m)))b.fueraCentro++
   }else assert.equal(prev,actual)
 }
}
const inicio=performance.now(),u0=process.cpuUsage()
const informe=muestreo(motores[0],({nombre,d})=>comparar(d,nombre),[],process.argv.includes('--completo'))
for(const d of partidas){
 for(const plano of [undefined,1,2,3,4,5,6,7,8,9,10])for(const lab of [false,true])comparar({...d,plano,lab},'relato')
}
const uso=process.cpuUsage(u0)
const salida={fuente:sha(resolve(D,'reanudar_recta.mjs')),banco:sha(resolve(D,'partidas_altas.mjs')),
 motores:motores.map(p=>p.archivos),n,serie:huella.digest('hex'),informe,resumen,comparacionesExactas:2*n,
 lecturas:6*n,capas:12*n,cambiosEntreCopias:0,segundosCPU:(uso.user+uso.system)*.000001,msPared:performance.now()-inicio}
console.log(JSON.stringify({n,informe,resumen}))
if(process.argv.includes('--guardar'))write(resolve(SAL,'Continuidad.json'),JSON.stringify(salida,null,1)+'\n')
