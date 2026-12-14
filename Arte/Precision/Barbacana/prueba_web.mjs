// Control independiente de la misma superficie que usan las colisiones del prototipo.
import {bordeFaces,bordeVertices,bordeCells,bordeZ} from '../../../PrototipoWeb/borde.js'
import {height,wall,move,dist,path,barbacana,fixedObstacles} from '../../../PrototipoWeb/geo.js'
import rot from './roturas.json' with {type:'json'}
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const rep={},p=path(barbacana)
rep.node=process.version
rep.sha256=Object.fromEntries(['../../../PrototipoWeb/geo.js','../../../PrototipoWeb/borde.js','../../Nube/Borde.json','../../Nube/Pie0584.json','../../Subida/Pie0530B.json','../../Nube/suelo2025.json'].map(url=>[url.split('/').pop(),createHash('sha256').update(readFileSync(new URL(url,import.meta.url))).digest('hex')]))
const pts=(u,w)=>rot.O_local.map((a,i)=>a+u*rot.T[i]+w*rot.N[i])
let evaluaciones=0,delta=0,vacios=0
for(const [a,b,c,material] of bordeFaces){
 const A=bordeVertices[a], B=bordeVertices[b], C=bordeVertices[c]
 for(let i=0;i<=10;i++)for(let j=0;j<=10-i;j++){
   const k=10-i-j
   const [x,y,z]=A.map((v,id)=>(i*v+j*B[id]+k*C[id])/10)
   delta=Math.max(delta,Math.abs(height([x,y])-z))
   if(i*j*k&&bordeZ(x,y)===undefined)vacios++
   evaluaciones++
 }
}
assert(delta<.00002)
assert.equal(vacios,0)
rep.malla={triangulos:bordeFaces.length,evaluaciones,delta_max_z_m:delta,huecos_interiores:vacios}
let nCeldas=0
for(const clave of bordeCells){
   const i=Math.floor(clave/1000),j=clave%1000
   for(let a=0;a<9;a++)for(let b=0;b<9;b++){
      const x=-152.5+.5*(j+(a+.5)/9),y=152.5-.5*(i+(b+.5)/9)
      assert(Number.isFinite(bordeZ(x,y)))
      nCeldas++
   }
}
rep.puntos_interiores_celdas=nCeldas
rep.recorridos=[]
for(const [nombre,radio,animal] of [['Elvira',.275,false],['Mula',.57,true]]){
 const obs=fixedObstacles(true,true)
 const reg={nombre,radio,pruebas_transversales:0,cruces_frente:0,delta_max_desde_calle_m:0,delta_max_desde_alto_m:0,bloqueos_eje:0,muestras_eje:0}
 for(let i=0;i<=450;i++){
    const u=i*.05
    const a=pts(u,-3),b=pts(u,2.4)
    for(const [desde,hasta,cota] of [[a,b,'delta_max_desde_calle_m'],[b,a,'delta_max_desde_alto_m']]){
      const destino=move(desde,hasta,radio,true,obs,animal)
      const dh=Math.abs(height(desde)-height(destino))
      reg.pruebas_transversales++
      reg[cota]=Math.max(reg[cota],dh)
      if(dh>=6)reg.cruces_frente++
    }
 }
 for(const sentido of [-1,1]){
    let previo=p.at(sentido>0?50:73)
    for(let i=1;i<=460;i++){
       const q=p.at((sentido>0?50:73)+sentido*i*.05)
       const pos=move(previo,q,radio,true,obs,animal)
       if(dist(pos,q)>.0001||wall(q,radio,true))reg.bloqueos_eje++
       reg.muestras_eje++
       previo=q
    }
 }
 assert.equal(reg.cruces_frente,0)
 assert.equal(reg.bloqueos_eje,0)
 rep.recorridos.push(reg)
}
writeFileSync(new URL('./Prueba_web.json',import.meta.url),JSON.stringify(rep,null,2)+'\n')
console.log(rep)
