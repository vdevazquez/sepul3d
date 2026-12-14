// Recorridos angulares con el personaje y la mula quietos en las poses reales de los pasos.
import {readFileSync,writeFileSync} from 'node:fs'
import {gzipSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import {join} from 'node:path'
import {performance} from 'node:perf_hooks'
import assert from 'node:assert/strict'
import zona from './Pie0762.json' with {type:'json'}
import modelo from './Poses.json' with {type:'json'}
import {sueloDePrueba} from './suelo.mjs'
import {camaraDePrueba} from './camara.mjs'
import {limitarTechoSur,enGaleria,anticiparPilares} from './techo.js'
const leer=f=>readFileSync(new URL(f,import.meta.url))
const sha=f=>createHash('sha256').update(leer(f)).digest('hex')
const [destino]=process.argv.slice(2)
assert.ok(destino)
const borde=sueloDePrueba(true)
const {World,C}=await camaraDePrueba(false)
const {World:Ajustado}=await camaraDePrueba(true)
const {height,wall,dist,cameraRay}=await import('../../../PrototipoWeb/geo.js')
const n=x=>Math.round(x*1e6)/1e6
const origen=JSON.parse(leer('../../../Pruebas/Porte/Maniobras/cargarS1.json'))
const fotos=modelo.poses.filter(o=>!o.primera)
const pocas=fotos.filter((o,i)=>i%3===0||i===fotos.length-1)
const antes=[],despues=[],registros=[],puntos=[],casos=[]
let modificados=0,maxDelta=0,maxGiro=0,roces=0,previos=0,peores=0
let libreA=Infinity,libreB=Infinity,maxSaltoA=0,maxSaltoB=0
for(const [id,p]of pocas.entries())for(const plano of [.225,.6,.98])for(const zoom of [2.4,C.distanciaCamara,5.25]){
 const d=structuredClone(origen)
 d.lab=true;d.entry=-1;d.trail=[]
 d.p=p.elvira.slice(0,2);d.m=p.mula.slice(0,2);d.ma=p.rumbo_mula
 d.a=p.rumbo;d.yaw=p.rumbo;d.zoom=zoom;d.pitch=plano
 assert.ok(Math.abs(height(d.p)-p.elvira[2])<.000003)
 const w=new World(d),dd=structuredClone(d),ww=new Ajustado(dd),dt=1/60,h=height(d.p),eye=h+1.38
 for(let i=0;i<50;i++){w.camera(dt,false);ww.camera(dt,false)}
 let prevZ=null,prevR=null
 for(let i=0;i<=120;i++){
    d.yaw=p.rumbo+i*Math.PI/60
    const cam=w.camera(dt,false),q=cam.position,z=cam.z
    dd.yaw=d.yaw
    const ajuste=ww.camera(dt,false),dest=ajuste.position,Z=ajuste.z
    if(!cam.shoulder)casos.push([d.p,eye,q,z,1])
    const A=wall(q,.19,true,z)||z<height(q)+.126||(!cam.shoulder&&cameraRay(d.p,eye,q,z,true,w.fixed,true)<.999999)
    const B=wall(dest,.19,true,Z)||Z<height(dest)+.126||(!ajuste.shoulder&&cameraRay(dd.p,eye,dest,Z,true,ww.fixed,true)<.999999)
    if(A)previos++
    if(B)roces++
    if(B&&!A)peores++
    if(Math.abs(Z-z)>1e-6||dist(q,dest)>1e-6){
      modificados++
      maxDelta=Math.max(maxDelta,z-Z)
      maxGiro=Math.max(maxGiro,Math.abs(cam.pitch-ajuste.pitch)*180/Math.PI)
    }
    libreA=Math.min(libreA,z-height(q));libreB=Math.min(libreB,Z-height(dest))
    if(prevZ!==null){
      maxSaltoA=Math.max(maxSaltoA,Math.abs(prevZ-z))
      maxSaltoB=Math.max(maxSaltoB,Math.abs(prevR-Z))
    }
    const base=[registros.length,...d.p,h,...q]
    antes.push([...base,z,1.38,cam.yaw,cam.pitch].map(n));despues.push([registros.length,...d.p,h,...dest,Z,1.38,ajuste.yaw,ajuste.pitch].map(n))
    if(B&&!A&&puntos.length<6)puntos.push({pose:p,plano,zoom,i,cam,ajuste})
    prevZ=z;prevR=Z
 }
 registros.push({nombre:p.eje+' '+p.cuadro+' '+plano+' '+zoom,vuelta:p.vuelta,pose:id,entrada:p,plano,zoom})
}
const ensayos=[],procesador=[]
for(let j=0;j<7;j++){
 let cuenta=0
 const inicial=process.cpuUsage()
 const t=performance.now()
 for(const a of casos){
    if(limitarTechoSur(...a))cuenta++
    if(enGaleria(a[0])&&anticiparPilares(a[0],a[2])<1)cuenta++
 }
 const fin=performance.now()
 const cpu=process.cpuUsage(inicial)
 procesador.push(n((cpu.user+cpu.system)/casos.length))
 assert.ok(cuenta>0)
 ensayos.push(n((fin-t)*1000/casos.length))
}
for(const [nombre,v]of [['giroA',antes],['giroB',despues]]){
 const q={registros,pasadas:registros.length,lecturas:v.length,errores:nombre==='giroA'?previos:roces,
    min_ojo_m:n(nombre==='giroA'?libreA:libreB),max_incremento_m:n(nombre==='giroA'?maxSaltoA:maxSaltoB)}
 writeFileSync(join(destino,nombre+'.json'),JSON.stringify(q)+'\n')
 writeFileSync(join(destino,nombre+'.gz'),gzipSync(JSON.stringify(v),{level:3}))
}
const resumen={metodo:'World.camera con la mula a pie en 10 poses del banco. Tres inclinaciones, tres longitudes y giro completo en incrementos de tres grados a 60 Hz. Se ejecuta la cámara con y sin el control de altura sobre la misma posición y orientación. Siete pasadas de los cálculos de altura y retirada sobre las poses con cámara libre. Se excluye el segundo barrido de paredes. Se dan por separado el reloj transcurrido y el tiempo de proceso de Node, que incluye los hilos auxiliares del motor de JavaScript.',
  huellas:{suelo_efectivo:createHash('sha256').update(borde).digest('hex'),pie:sha('Pie0762.json'),motor:sha('../../../PrototipoWeb/motor.js'),viraje:sha('../../../PrototipoWeb/viraje.js'),distancia:sha('../../../PrototipoWeb/distancia.js'),montaje:sha('camara.mjs'),poses:sha('Poses.json'),techo:sha('techo.js'),bandas:sha('Techos.json'),reja:sha('../mobiliario_sur19.json'),apoyos:sha('../mobiliario_sur24.json'),control:sha('barrido.mjs')},
  posiciones:pocas.length,pasadas:registros.length,lecturas:antes.length,brazo_libre:casos.length,
  modificados,porcentaje:n(100*modificados/antes.length),mayor_descenso_m:n(maxDelta),mayor_correccion_grados:n(maxGiro),roces_antes:previos,roces_luego:roces,nuevos_roces:peores,
  menor_cota_relativa_m:[n(libreA),n(libreB)],mayor_salto_z_m:[n(maxSaltoA),n(maxSaltoB)],
  microsegundos_proceso_por_llamada:procesador,mediana_microsegundos_proceso:procesador.slice().sort((a,b)=>a-b)[3],
  microsegundos_por_llamada:ensayos,mediana_microsegundos:ensayos.slice().sort((a,b)=>a-b)[3],puntos}
writeFileSync(join(destino,'Giros.json'),JSON.stringify(resumen,null,1)+'\n')
console.log('Barrido',resumen.lecturas,'Ajustados',modificados,'Roce nuevo',peores)
