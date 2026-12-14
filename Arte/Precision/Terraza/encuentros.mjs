// Cruce de los dos vecinos con Elvira quieta en el tramo del pie de la terraza.
import {World,spawn} from '../../../PrototipoWeb/motor.js'
import {dist,main,pasoLab,wall,invadido,height,nearObstacle} from '../../../PrototipoWeb/geo.js'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const url=n=>new URL(n,import.meta.url),sha=n=>createHash('sha256').update(readFileSync(url(n))).digest('hex')
const nombres=['encuentros.mjs','Pie0817.json',...['geo.js','borde.js','transeuntes.js','motor.js','control.json','contornos.json'].map(n=>'../../../PrototipoWeb/'+n)]
const huellas=Object.fromEntries(nombres.map(n=>[n,sha(n)]))
const dt=1/60,r=x=>+x.toFixed(7)
const resultados={huellas,casos:0,descartados:[],resumen:[],observaciones:0,parados:0,solapes:0}
for(let s=66;s<=75;s+=.25)for(const lateral of [-.50,0,.50]){
 const antes=pasoLab.at(s-.1),despues=pasoLab.at(s+.1),d=dist(antes,despues)
 const p=pasoLab.at(s);p[0]+=lateral*(despues[1]-antes[1])/d;p[1]-=lateral*(despues[0]-antes[0])/d
 if(wall(p,.275,true)||invadido(p,.275)){resultados.descartados.push([s,lateral]);continue}
 const data=spawn();Object.assign(data,{lab:true,entry:-1,p,t:40});data.s.minuto=563.6+.47*40
 const w=new World(data)
 if(!w.configure(false,true)||w.solid.some(o=>nearObstacle(p,o,.275))){resultados.descartados.push([s,lateral]);continue}
 resultados.casos++
 const ant=[],retenidos=[0,0],m={s,lateral,p:p.map(r),maxima:0,parado:0,solapes:0,vecinos:[0,0],maximaEnRecorte:0}
 for(let i=0;i<60*34;i++){
  w.step(dt)
  for(let id=0;id<2;id++){
   const a=ant[id],b=w.vecinos.gente[id]?.p;ant[id]=b
   if(!a||!b||b[1]<-6.75||b[1]>4.4||b[0]<47||b[0]>54)continue
   const v=dist(a,b)/dt,pend=Math.abs(height(a)-height(b))/Math.max(.0005,dist(a,b))
   resultados.observaciones++;m.vecinos[id]++
   if(v<.04){
    m.parado++;resultados.parados++;retenidos[id]++
    if(retenidos[id]>(m.racha?.n??0))m.racha={id,xy:b.map(r),fin_s:r(data.t),n:retenidos[id]}
   }else retenidos[id]=0
   if(dist(b,p)<.5315||wall(b,.2565,true)||invadido(b,.2565)){
    resultados.solapes++;m.solapes++
   }
   if(pend>m.maxima)Object.assign(m,{maxima:r(pend),xy:b.map(r),pk:r(main.near(b).m),vel:r(v),id})
   if(b[0]>=50&&b[0]<(b[1]<=1.5?52:51.5)&&b[1]<=4&&b[1]>-2.5&&pend>m.maximaEnRecorte)Object.assign(m,{maximaEnRecorte:r(pend),xyRecorte:b.map(r)})
  }
 }
 resultados.resumen.push(m)
}
const orden=resultados.resumen.sort((a,b)=>b.maxima-a.maxima)
console.log(resultados.casos,resultados.observaciones,resultados.parados,resultados.solapes,resultados.descartados.length)
console.log(orden.slice(0,2),orden.filter(k=>k.maxima>.3).length,Math.max(...orden.map(k=>k.maximaEnRecorte)))
assert.equal(resultados.solapes,0)
assert(orden.every(e=>e.maxima<.20&&e.vecinos.every(k=>k>0)))
for(const n of nombres)assert.equal(sha(n),huellas[n],'Cambió la fuente '+n)
if(process.argv.includes('--guardar'))writeFileSync(url('Encuentros.json'),JSON.stringify(resultados,null,2)+'\n')
