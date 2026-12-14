// Sólo se leen partidas de referencia generadas por las pruebas del proyecto.
// Comprobación narrativa con clases de producción sin cargar WebGL ni el almacenamiento personal.
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync,readdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {World,restore,comienzo} from '../../../../../../PrototipoWeb/motor.js'
import {PLANO} from '../../../../../../PrototipoWeb/continuidad.js'
import {mundo,diario,actuar,validar} from '../../../../../../PrototipoWeb/mision.js'
import {llegada} from '../../../../../../PrototipoWeb/llegada.js'
import {estorbaLevante} from '../../../../../../PrototipoWeb/recuperarLevante.js'
import {invadido,dist} from '../../../../../../PrototipoWeb/geo.js'
import C from '../../../../../../PrototipoWeb/control.json' with {type:'json'}
const archivo=p=>new URL(p,import.meta.url)
const sha=x=>createHash('sha256').update(x).digest('hex')
const copia=x=>JSON.parse(JSON.stringify(x))
const dir='../../../../../../Pruebas/Mision/Partidas/'
const pruebas=new Map()
const salida={nota:'Los encuentros y efectos proceden de las pruebas de Los dos sacos. Las posiciones se sustituyen en memoria para forzar la reanudación sobre un obstáculo nuevo. El ensayo no presupone haber seguido dichos trayectos.',node:process.version,plano:PLANO,originales:{},grupos:[],total:0,con_ramal:0,con_dos_sacos:0,con_un_saco:0,con_hilo:0,mixtas:0,consecuencias:{},reaperturas_sin_traslado:0}
for(const fila of readdirSync(archivo(dir)).filter(f=>/^0[1-9]_.*\.json$/.test(f)).sort()){
 const txt=readFileSync(archivo(dir+fila))
 const datos=restore(JSON.parse(txt))
 pruebas.set(fila,datos)
 salida.originales[fila]=sha(txt)
}
assert.equal(pruebas.size,9)
for(const ramal of [true,false]){
 const d=comienzo()
 const acciones=['ines.ocho','cuenta.seis','martin.permiso','corral.marca','martin.confesion','sol.pacto','mula.tomar','corral.cargarS1','corral.cargarS2']
 if(!ramal)acciones.push('mula.soltar')
 for(const a of acciones){
  const r=actuar(d.s,...a.split('.'),{mulaCerca:true})
  assert(r.ok,a+' · '+r.texto)
 }
 assert(validar(d.s))
 assert.equal(d.s.ramal,ramal)
 pruebas.set('Cargada · '+(ramal?'atada':'suelta'),d)
}
// Casos de reanudacion.mjs y mixtas.mjs. Coordenadas XY en metros y ángulo en radianes.
const cerca=[
 [[-72.7367326557,39.9130082796],[-75.1923351399,40.562328262],2.92973624547],
 [[-74.4566777584,42.7109978149],[-73.6463148169,44.7563124369],5.54463929404],
 [[-73.7898948881,42.7463206633],[-73.6766069533,44.9434018734],3.97471945998]
]
const lejos=[
 [[-36.31547,26.85157],[-75.2,45.12],0],
 [[-74.45,41.30],[-36.31547,26.85157],0],
 [[-19.704115,-43.76054],[-75.2,45.12],0],
 [[-75.24,45.10],[-19.704115,-43.76054],0]
]
const memoria=d=>copia([d.s,mundo(d.s),diario(d.s),d.hilo,d.trail,d.t,d.sceneTime,d.entry])
const suma=createHash('sha256')
for(const [nombre,d] of pruebas){
 const grupo={nombre,ramal:d.s.ramal,ubicacion:d.s.sacos,resolucion:d.s.resolucion,n:0}
 for(const plano of [undefined,1,2,3,4,5,6,7])for(const hilo of [false,true])for(const [i,[p,m,ma]] of (d.s.ramal?cerca:[...cerca,...lejos]).entries()){
  const v={...copia(d),p:p.slice(),m:m.slice(),ma,lab:true,plano,entry:-1,impulso:[.42,.13]}
  if(hilo){
   v.trail=[llegada.at(-1.5),llegada.at(-.7),llegada.at(.1),llegada.at(.9)]
   v.hilo={resta:0,distancia:.21}
  }else{
   v.trail=[]
   delete v.hilo
  }
  const antes=memoria(v)
  assert(estorbaLevante(v))
  const w=new World(restore(copia(v)))
  const t=w.data
  assert(w.ajustePlano)
  assert.equal(t.plano,PLANO)
  assert.deepEqual(memoria(t),antes)
  assert.equal(t.impulso,undefined)
  assert(!estorbaLevante(t))
  assert(!invadido(t.p,C.radioElvira-.0005)&&!invadido(t.m,C.radioMula-.0005))
  if(t.s.ramal)assert(dist(t.p,t.m)<=3.10+1e-9)
  const nueva=new World(restore(copia(t)))
  assert(!nueva.ajustePlano)
  assert.deepEqual(memoria(nueva.data),antes)
  assert.deepEqual(nueva.data.p,t.p)
  assert.deepEqual(nueva.data.m,t.m)
  assert.equal(nueva.data.ma,t.ma)
  suma.update(JSON.stringify([nombre,plano,hilo,i,t.p,t.m,t.ma,antes])+'\n')
  if(i>=cerca.length)salida.mixtas++
  salida.total++;grupo.n++;salida.reaperturas_sin_traslado++
  if(t.s.ramal)salida.con_ramal++
  const carga=Object.values(t.s.sacos).filter(x=>x==='mula').length
  if(carga===1)salida.con_un_saco++
  if(carga===2)salida.con_dos_sacos++
  salida.consecuencias[t.s.resolucion]=1+(salida.consecuencias[t.s.resolucion]||0)
  if(hilo)salida.con_hilo++
 }
 salida.grupos.push(grupo)
}
salida.firma=suma.digest('hex')
console.log(salida.total,salida.consecuencias,salida.con_un_saco,salida.con_dos_sacos,salida.firma)
if(process.argv.includes('--guardar'))writeFileSync(archivo('Reapertura.json'),JSON.stringify(salida,null,1)+'\n')
