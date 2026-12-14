// Orientación arbitraria, dos puntos de vista laterales y los tres módulos.
import {readFileSync as read,existsSync as existe,writeFileSync as write}from'node:fs'
import {fileURLToPath}from'node:url'
import {dirname,resolve}from'node:path'
import {createHash}from'node:crypto'
import {escaleraAlta}from'./recta.mjs'
import assert from'node:assert/strict'
const D=dirname(fileURLToPath(import.meta.url)),S=process.env.S||resolve(D,'..')
const SAL=process.env.RECTA_OUT||D
const fuente=k=>existe(resolve(SAL,k))?resolve(SAL,k):resolve(D,k)
const leer=f=>JSON.parse(read(f))
const sha=f=>createHash('sha256').update(read(f)).digest('hex')
const ref=leer(resolve(S,'medicion_desembarco.json'))
const taller=leer(fuente('Taller.json')),perfil=leer(fuente('Perfil_recta.json'))
const modulos=[]
for(const m of Object.values(perfil.modulos)){
 const a=escaleraAlta(ref,m,taller)
 let n=0,vuelta=0,fuera=0,error=0,estaciones=0
 const anterior=(x,z)=>24+x*.118-z*.071
 for(let e=-2.64;e<3.31;e+=.2371)for(let t=87.1;t<92.58;t+=.08311){
    const p=a.mundo(t,e),q=a.proyectar(p)
    vuelta=Math.max(vuelta,Math.abs(t-q.t),Math.abs(e-q.e))
    assert.equal(q.z,a.cota(p));estaciones++
    for(let i=0;i<16;i++){
       const yaw=i*Math.PI/8,cos=Math.cos(yaw),sen=Math.sin(yaw),z0=106.5387
       const fn=a.apoyoLocal(p,yaw,z0,anterior)
       for(const x of [-.173,.095,.164])for(const z of [-.3288,-.09113,.0779,.2911]){
          const xyz=[p[0]+x*cos-z*sen,p[1]-x*sen-z*cos]
          const h=a.cota(xyz),local=fn(x,z)
          if(h===null){fuera++;assert.equal(local,anterior(x,z))}
          else error=Math.max(error,Math.abs(local+z0-h))
          n++
       }
    }
 }
 assert(vuelta<1.e-6&&error<1.e-6)
 modulos.push({n:m.n,estaciones,consultas:n,fuera,vuelta_m:vuelta,error_m:error})
}
const res={metodo:'Se contrasta el cálculo local de pisada con la transformación directa del juego a XY y la cota escalar de la misma hipótesis, a 16 rumbos sobre una malla de estaciones interiores y exteriores. Se comprueba la recuperación de la función original fuera del paño. No valida la geometría real.',
    fuentes:{api:sha(resolve(D,'recta.mjs')),compas:sha(resolve(D,'compas.mjs')),perfil:sha(fuente('Perfil_recta.json')),taller:sha(fuente('Taller.json')),eje:sha(resolve(S,'medicion_desembarco.json'))},modulos}
console.log(modulos)
if(process.argv.includes('--guardar'))write(resolve(SAL,'Consulta.json'),JSON.stringify(res,null,1)+'\n')

