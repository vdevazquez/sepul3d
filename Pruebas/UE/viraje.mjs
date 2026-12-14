// Verifica el código C++ de las medias vueltas con la entrada real del motor web.
// Se devuelve a ambos núcleos el mismo desplazamiento después de la colisión.
// No se usa un intérprete en Unreal. El ejecutable de prueba acaba al terminar.
import {readFileSync,writeFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {World,spawn,C} from '../../PrototipoWeb/motor.js'
import {avanzarTeclas,completarPaso,mando} from '../../PrototipoWeb/viraje.js'
const raiz=fileURLToPath(new URL('../..',import.meta.url))
const firma=n=>createHash('sha256').update(readFileSync(join(raiz,n))).digest('hex')
const datos=[C.aceleracion,C.frenada,C.correr,C.giroManual,C.aceleracionGiro]
const entrada=[datos.join(' ')],grupos=[]
let muestras=0
let caso
const crear=(nombre,a,v)=>{
  caso={nombre,muestras:0,roces:0}
  grupos.push(caso)
  entrada.push(['R',a,...v].join(' '))
}
function guardar(w,dt,rumbo,meta,pre){
 const m=w.mando
 const aceptada=[m.vx,m.vy]
 entrada.push(['P',dt,rumbo,meta,...aceptada,...pre,w.data.a,...w.vel,m.giro,m.ax,m.ay,m.rozamiento||0].join(' '))
 muestras++
 caso.muestras++
 if(Math.hypot(m.vx-pre[0],m.vy-pre[1])>.012)caso.roces++
}
function prev(w,dir,v,h){return avanzarTeclas(w.vel,w.data.a,w.mando.giro,dir,v,h,w.mando.rozamiento)}
// Las mismas 30 secuencias de Pruebas/Movimiento/teclado.mjs a 60 Hz.
for(const run of [false,true])for(const avance of [false,true])for(const grados of [0,45,90,135,180,-135,-90,-45]){
 if(avance&&!grados)continue
 const w=new World(Object.assign(spawn(),{p:[71,-28],a:0,yaw:0,entry:-1,lab:true}))
 crear((run?'correr':'andar')+(avance?' en marcha ':' en reposo ')+grados,w.data.a,w.vel)
 for(const [n,giro,activo] of [[avance?(run?65:37):0,0,true],[run?105:65,grados,true],[42,0,false]]){
  const a=giro/(180/Math.PI),x=activo?Math.sin(a):0,y=activo?Math.cos(a):0,h=1/60
  for(let i=0;i<n;i++){
   const dir=w.data.yaw+Math.atan2(x,y)
   const meta=(run?C.correr:C.andar)*Math.min(1,Math.hypot(x,y))
   const propuesta=prev(w,dir,meta,h)
   w.step(h,{x,y,run:activo&&run})
   guardar(w,h,dir,meta,propuesta)
  }
 }
}
const pasosJuego=muestras
// Un banco local permite repetir resbalamiento tangencial y choque frontal
// con la misma normal de contacto aunque el equipo no tenga el editor.
for(const hz of [24,30,60,90,120,144])for(const px of [-1,0,1])for(const v of [0,1.65,4.2]){
 const h=1/hz
 const w={vel:[.6*v,.8*v],data:{a:Math.atan2(.6,.8)},mando:mando([.6*v,.8*v])}
 crear('roce '+hz+' Hz · '+px+' px · '+v+' m/s',w.data.a,w.vel)
 const norte=w.data.a
 for(const [s,r,meta,recorte] of [[.28,0,v,0],[.45,0,C.correr,1],[.25,.25,C.correr,2],[.86,Math.PI+px*.004,C.andar,0],[.48,1.7,C.subir,0],[.38,-1.7,C.cargada,0],[.8,0,0,0]]){
   for(let j=0;j<Math.round(s*hz);j++){
     const dir=norte+r
     const propuesta=prev(w,dir,meta,h)
     w.vel=propuesta
     const d=propuesta.map((v,k)=>(recorte===2||recorte===1&&k===1)?0:v*h)
     w.speed=Math.hypot(...d)/h
     completarPaso(w,[0,0],d,h,meta?dir:null,false)
     guardar(w,h,dir,meta,propuesta)
   }
 }
}
const informe=join(raiz,'Pruebas/UE/Viraje.json')
const h=['Pruebas/UE/viraje.cpp','Pruebas/UE/viraje.mjs','Source/Sepulveda/Nucleo/Viraje.h',
          ...['control.json','viraje.js','motor.js','geo.js'].map(x=>'PrototipoWeb/'+x)]
 const fuente=Object.fromEntries(h.map(s=>[s,firma(s)]))
 const resumen={protocolo:'World.step en el banco del teclado y apoyo sintético contra una normal fija. Misma velocidad admitida tras cada paso. Comparación de velocidad solicitada y conservada, giro de raíz y aceleración. E y N en metros. Sin Unreal Editor.',
   fuente,pasosJuego,pasosBanco:muestras-pasosJuego,casos:grupos.length,limite:1e-7,series:grupos}
 if(process.argv.includes('--comprobar'))assert.deepEqual(JSON.parse(readFileSync(informe)),resumen)
 else writeFileSync(informe,JSON.stringify(resumen,null,1)+'\n')
entrada.push(['F',muestras,grupos.length].join(' '))
process.stdout.write(entrada.join('\n')+'\n')
