import {distanciaMinima} from './interseccion.mjs'
import {World,spawn,bearing} from '../../../PrototipoWeb/motor.js'
import {dist,height,wall,main} from '../../../PrototipoWeb/geo.js'
import {bordeCells} from '../../../PrototipoWeb/borde.js'
import {persona,sueloVisual} from '../../../PrototipoWeb/figuras.js'
import {situar} from '../../../PrototipoWeb/pisadas.js'
import {Vector3} from '../../../PrototipoWeb/node_modules/three/build/three.module.js'
import piso from './Pie0551.json' with {type:'json'}
import control from './Resultados.json' with {type:'json'}
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const activa=piso.celdas.every(([i,j])=>bordeCells.has(i*1000+j))
const {A,T,N}=control
const xy=(s,d)=>A.map((v,i)=>v+T[i]*s+N[i]*d)
const nrm=v=>+v.toFixed(5)
const perfil=(p,v,w)=>p.reduce((r,x,i)=>r+(x-v[i])*w[i],0)
const resumen=arr=>{const a=arr.sort((a,b)=>a-b);return [0,.5,.95,.99,1].map(x=>nrm(a[Math.round(x*(a.length-1))]))}
const codigo=name=>createHash('sha256').update(readFileSync(new URL(name,import.meta.url))).digest('hex')
const dt=1/60,pie=new Vector3(),trazas=[],sesgo=[],pasos=[],maximo=[],alturas=[],xyz=[]
let penetraciones=0,volando=0,choques=0,anclas=0,peor=0,flota=0,peorEje=0
for(let m=0;m<main.length;m+=.1){
 const p=main.at(m),s=perfil(p,A,T),d=perfil(p,A,N)
 if(s>0&&s<14.614)peorEje=Math.max(peorEje,5.39-d)
}
const llave=v=>v.toArray().map(nrm).join(',')
for(let s of Array.from({length:13},(_,i)=>i+1))for(let andar of [true,false])for(let dir of [1,-1])for(let ojo of [false,true]){
 const d=spawn(),inicial=dir===1?1.83:5.76,fin=dir===1?5.76:1.83
 d.p=xy(s,inicial);d.yaw=d.a=bearing(d.p,xy(s,fin));d.lab=true;d.entry=-1
 const w=new World(d),malla=ojo?null:persona('elvira')
 let distancia=0,salto=0,desplaza=0,giro=0,contactos=0,i=0
 let anterior=null,z=height(d.p)
 // Una posición por vértice, incluida la suela más baja.
 if(malla)for(const b of malla.userData.apoyos){
   const g=b.geometry.attributes.position,puntos=new Map()
   for(let j=0;j<12;j++){const v=new Vector3().fromBufferAttribute(g,j);puntos.set(llave(v),v)}
   b.userData.lectura=[...puntos.values()].filter(v=>v.y<.074)
   assert(b.userData.lectura.length===12)
 }
 for(;i<240;i++){
   const pos=[...d.p];w.step(dt,{y:1,run:!andar})
   const h=height(d.p),cam=w.camera(dt,ojo,false)
   distancia+=dist(pos,d.p)
   if(wall(cam.position,.125,true,cam.z)||cam.z<height(cam.position)+.126)choques++
   if(i>10&&anterior){
     const n=Math.hypot(cam.z-anterior.z,dist(cam.position,anterior.position))
     desplaza=Math.max(desplaza,n)
     salto=Math.max(salto,Math.abs(h-z));alturas.push(Math.abs(h-z));xyz.push(n)
   }
   anterior=cam;z=h
   sesgo.push(Math.abs(sueloVisual(d.p)-h))
   if(malla){
     const floor=situar(malla,d.p,d.a)
     malla.userData.animate(d.t,w.speed,0,false,floor)
     malla.updateMatrixWorld(true)
     for(const b of malla.userData.apoyos){
       const planta=[]
       for(const v of b.userData.lectura){
         pie.copy(v).applyMatrix4(b.matrixWorld)
         planta.push([pie.x,-pie.z,pie.y])
       }
       const menor=distanciaMinima(planta)
       if(menor<-.0002)penetraciones++
       peor=Math.min(peor,menor)
       if((b.userData.vuelo??0)<1e-6){
         anclas++;contactos++;pasos.push(menor)
         if(menor>.0002)volando++
         flota=Math.max(flota,menor)
       }
     }
   }
   if((perfil(d.p,A,N)-fin)*dir>=0)break
 }
 trazas.push({s,dir,andar,ojo,cuadros:i+1,fin:i<240,contactos,distancia:nrm(distancia),salto:nrm(salto),desplaza:nrm(desplaza)})
}
const resumenMotor={completo:trazas.every(t=>t.fin),ensayos:trazas.length,cuadros:trazas.reduce((r,t)=>r+t.cuadros,0),choques,anclas,
 penetraciones,flotaciones:volando,penetracionMaxima_mm:nrm(-1000*peor),flotaMaxima_mm:nrm(flota*1000),
 contacto_m:resumen(pasos),saltos_m:resumen(alturas),camara_m:resumen(xyz),desviacion_suelo_m:resumen(sesgo),eje_afectado:peorEje>0}
console.log(resumenMotor)
const informe={activa,metodo:'Desde 1,83 hasta 5,76 m de distancia a la fachada, y vuelta. Trece ejes paralelos, andar y correr, primera y tercera persona a 60 Hz. Se recorta la suela con cada cara de suelo para medir la separación mínima en tercera persona. Los contadores señalan penetraciones o flotación mayores de 0,2 mm. Los cuantiles son mínimo, mediana, p95, p99 y máximo.',motor:codigo('../../../PrototipoWeb/motor.js'),modelo:codigo('../../../PrototipoWeb/figuras.js'),base:codigo('../../../PrototipoWeb/borde.js'),malla:codigo('Pie0551.json'),resumen:resumenMotor,trazas}
if(process.argv.includes('--guardar'))writeFileSync(new URL(activa?'Paso.json':'SinRecorte.json',import.meta.url),JSON.stringify(informe,null,2)+'\n')
assert(resumenMotor.completo&&!choques)
assert(!penetraciones&&!volando&&!resumenMotor.eje_afectado)

