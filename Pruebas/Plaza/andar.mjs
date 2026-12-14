import {World,comienzo} from '../../PrototipoWeb/motor.js'
import {main,wall,dist,height,nearObstacle} from '../../PrototipoWeb/geo.js'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import vistas from '../../PrototipoWeb/vistas.json' with {type:'json'}
import opticas from '../../Arte/Geometria/Opticas.json' with {type:'json'}
const url=k=>new URL(k,import.meta.url),leer=k=>readFileSync(url(k),'utf8')
const archivos=['recorrido.js','../../PrototipoWeb/geo.js','../../PrototipoWeb/motor.js','../../PrototipoWeb/vistas.json']
const huellas=Object.fromEntries(archivos.map(k=>[k,createHash('sha256').update(leer(k)).digest('hex')]))
const iniciar=Function('return ('+leer('recorrido.js')+'\n)')()
const nuevo=comienzo()
nuevo.lab=true
const w=new World(nuevo),d=w.data,opt={eye:false,gentle:false}
w.configure(false,true)
globalThis.game={main,w,opt,tick:(dt,u)=>w.step(dt,u)}
const puntos=vistas.filter(v=>['C100','C101','C102'].includes(v.id)).map(v=>({...v,z:opticas[v.id].xyz[2]}))
const pasos=[],choques=[],velocidades=[]
let subida=0,bajada=0
const inspeccion=({i,m,vista:v,u,vertical,anterior,meta})=>{
 const z=height(d.p),salto=z-height(anterior)
 subida+=Math.max(0,salto)
 bajada+=Math.max(0,-salto)
 const medir=[wall(d.p,.2745,d.lab),wall(v.position,.12,d.lab,v.z),w.fixed.some(o=>nearObstacle(d.p,o,.2745)),v.z<height(v.position)+.12]
 if(medir.some(Boolean))choques.push({i,meta,p:d.p,pruebas:medir.map(Boolean)})
 assert(Math.abs(u.y||0)<=1&&Math.abs(u.turn||0)<=2.5)
 velocidades.push(w.speed)
 if(i%30===0)pasos.push({i,m,meta,p:d.p.slice(),z,camara:[...v.position,v.z],rumbo:v.yaw,inclinacion:v.pitch})
}
const r=iniciar({vistas:puntos,inspeccion})
const fotos=[]
let f
do{
 f=r.avanzar()
 if(!f.fin){fotos.push(f);console.log(f.i,f.id,...f.p,f.error)}
}while(!f.fin)
console.log(f.i,f.m,subida,bajada,choques.length,choques.slice(0,2))
assert.deepEqual(fotos.map(f=>f.id),['C101_Tercera','C101','C102_Tercera','C102','C100_Tercera','C100'])
assert.equal(choques.length,0)
assert(Math.max(...velocidades)<1.651)
for(const foto of f.fotos){
 const b=opticas[foto.id],v=foto.vista
 assert(foto.error<.04&&Math.abs(v.z-height(foto.p)-1.65)<1e-6&&v.shoulder)
 foto.desvioOjo_m=v.z-b.xyz[2]
 foto.etrs89=[437250+foto.p[0],4572050+foto.p[1],900+v.z]
}
const salida={metodo:'Partida nueva, avance y giro de mando a 60 Hz. Sin colocar al personaje. Se usa V en las tres paradas y se vuelve a la tercera persona entre ellas.',huellas,vistas:puntos,tiempo_s:f.i/60,distancia_m:f.m,subida_m:subida,bajada_m:bajada,velocidadMaxima:Math.max(...velocidades),choques,partida:f.inicio,fotos:f.fotos,pasos}
if(process.argv.includes('--guardar'))writeFileSync(url('Recorrido.json'),JSON.stringify(salida,null,1)+'\n')
